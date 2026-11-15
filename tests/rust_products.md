```rust
// FILE: src/main.rs

#![deny(warnings)]

use std::{
    sync::{Arc, Mutex},
};

use axum::{
    async_trait,
    extract::{FromRequestParts, Json, Path, State},
    http::{self, Request, StatusCode},
    response::{IntoResponse, Response},
    routing::{get, post},
    Json as AxumJson, Router,
};
use serde::{Deserialize, Serialize};
use thiserror::Error;
use tower::ServiceExt; // for `oneshot` in tests

/// Product model stored in‑memory.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
struct Product {
    id: u32,
    name: String,
    price_cents: u32,
}

/// Payload used when creating a new product.
#[derive(Debug, Clone, Serialize, Deserialize)]
struct CreateProduct {
    name: String,
    price_cents: u32,
}

/// Shared application state.
type AppState = Arc<Mutex<Vec<Product>>>;

/// Central error type for the API. Implements `IntoResponse` so it can be returned
/// from any handler.
#[derive(Debug, Error)]
enum AppError {
    #[error("not found")]
    NotFound,
    #[error("bad request: {0}")]
    BadRequest(String),
    #[error(transparent)]
    Internal(#[from] anyhow::Error),
}

impl IntoResponse for AppError {
    fn into_response(self) -> Response {
        let (status, error_message) = match self {
            AppError::NotFound => (StatusCode::NOT_FOUND, self.to_string()),
            AppError::BadRequest(_) => (StatusCode::UNPROCESSABLE_ENTITY, self.to_string()),
            AppError::Internal(_) => (StatusCode::INTERNAL_SERVER_ERROR, self.to_string()),
        };
        let body = AxumJson(serde_json::json!({ "error": error_message }));
        (status, body).into_response()
    }
}

// Convert JSON extraction errors into `BadRequest`.
impl From<axum::extract::rejection::JsonRejection> for AppError {
    fn from(err: axum::extract::rejection::JsonRejection) -> Self {
        AppError::BadRequest(err.body_text())
    }
}

/// Return the whole product list.
///
/// **GET** `/products`
async fn list_products(State(state): State<AppState>) -> Result<AxumJson<Vec<Product>>, AppError> {
    let guard = state.lock().map_err(|e| AppError::Internal(e.into()))?;
    Ok(AxumJson(guard.clone()))
}

/// Return a single product by its `id`.
///
/// **GET** `/products/:id`
async fn get_product(
    Path(id): Path<u32>,
    State(state): State<AppState>,
) -> Result<AxumJson<Product>, AppError> {
    let guard = state.lock().map_err(|e| AppError::Internal(e.into()))?;
    guard
        .iter()
        .find(|p| p.id == id)
        .cloned()
        .map(AxumJson)
        .ok_or(AppError::NotFound)
}

/// Create a new product. The server generates the `id`.
///
/// **POST** `/products`
/// Body: `CreateProduct` JSON
async fn create_product(
    State(state): State<AppState>,
    Json(payload): Json<CreateProduct>,
) -> Result<(StatusCode, AxumJson<Product>), AppError> {
    // Basic validation – price must be non‑zero.
    if payload.price_cents == 0 {
        return Err(AppError::BadRequest(
            "price_cents must be greater than 0".into(),
        ));
    }

    let mut guard = state.lock().map_err(|e| AppError::Internal(e.into()))?;
    let next_id = guard.last().map(|p| p.id + 1).unwrap_or(1);
    let product = Product {
        id: next_id,
        name: payload.name,
        price_cents: payload.price_cents,
    };
    guard.push(product.clone());
    Ok((StatusCode::CREATED, AxumJson(product)))
}

#[tokio::main]
async fn main() {
    // Initialise empty in‑memory store.
    let state: AppState = Arc::new(Mutex::new(Vec::new()));

    // Build the router.
    let app = Router::new()
        .route("/products", get(list_products).post(create_product))
        .route("/products/:id", get(get_product))
        .with_state(state);

    // Run the server.
    let addr = std::net::SocketAddr::from(([127, 0, 0, 1], 3000));
    println!("Listening on http://{addr}");
    axum::Server::bind(&addr)
        .serve(app.into_make_service())
        .await
        .expect("server failed");
}

/* ==================== TESTS ==================== */

#[cfg(test)]
mod tests {
    use super::*;
    use axum::body::Body;
    use hyper::Request;

    fn app_with_state(state: AppState) -> Router {
        Router::new()
            .route("/products", get(list_products).post(create_product))
            .route("/products/:id", get(get_product))
            .with_state(state)
    }

    #[tokio::test]
    async fn test_list_empty() {
        let state: AppState = Arc::new(Mutex::new(Vec::new()));
        let app = app_with_state(state);

        let request = Request::builder()
            .uri("/products")
            .method(http::Method::GET)
            .body(Body::empty())
            .unwrap();

        let response = app.oneshot(request).await.unwrap();
        assert_eq!(response.status(), StatusCode::OK);

        let body_bytes = hyper::body::to_bytes(response.into_body()).await.unwrap();
        let products: Vec<Product> = serde_json::from_slice(&body_bytes).unwrap();
        assert!(products.is_empty());
    }

    #[tokio::test]
    async fn test_create_and_get_product() {
        let state: AppState = Arc::new(Mutex::new(Vec::new()));
        let app = app_with_state(state.clone());

        // ---- Create ----
        let new_product = serde_json::json!({
            "name": "Test Widget",
            "price_cents": 1234
        });
        let request = Request::builder()
            .uri("/products")
            .method(http::Method::POST)
            .header(http::header::CONTENT_TYPE, "application/json")
            .body(Body::from(new_product.to_string()))
            .unwrap();

        let response = app.clone().oneshot(request).await.unwrap();
        assert_eq!(response.status(), StatusCode::CREATED);

        let body_bytes = hyper::body::to_bytes(response.into_body()).await.unwrap();
        let created: Product = serde_json::from_slice(&body_bytes).unwrap();
        assert_eq!(created.id, 1);
        assert_eq!(created.name, "Test Widget");
        assert_eq!(created.price_cents, 1234);

        // ---- Get ----
        let request = Request::builder()
            .uri("/products/1")
            .method(http::Method::GET)
            .body(Body::empty())
            .unwrap();

        let response = app.oneshot(request).await.unwrap();
        assert_eq!(response.status(), StatusCode::OK);

        let body_bytes = hyper::body::to_bytes(response.into_body()).await.unwrap();
        let fetched: Product = serde_json::from_slice(&body_bytes).unwrap();
        assert_eq!(fetched, created);
    }

    #[tokio::test]
    async fn test_get_not_found() {
        let state: AppState = Arc::new(Mutex::new(Vec::new()));
        let app = app_with_state(state);

        let request = Request::builder()
            .uri("/products/999")
            .method(http::Method::GET)
            .body(Body::empty())
            .unwrap();

        let response = app.oneshot(request).await.unwrap();
        assert_eq!(response.status(), StatusCode::NOT_FOUND);

        let body_bytes = hyper::body::to_bytes(response.into_body()).await.unwrap();
        let err: serde_json::Value = serde_json::from_slice(&body_bytes).unwrap();
        assert_eq!(err["error"], "not found");
    }
}
```