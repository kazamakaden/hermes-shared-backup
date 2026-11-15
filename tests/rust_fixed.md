```rust
// FILE: src/main.rs
//! Simple in‑memory product API using **axum 0.7**.
//! - `list_products` – GET /products → 200 JSON<[Product]>
//! - `get_product`   – GET /products/:id → 200 JSON<Product> or 404
//! - `create_product`– POST /products   → 201 JSON<Product>

use axum::{
    async_trait,
    extract::{FromRequestParts, Path, State},
    http::{self, Method, Request, StatusCode},
    response::{IntoResponse, Json},
    routing::{get, post},
    Router,
};
use serde::{Deserialize, Serialize};
use serde_json::json;
use std::{
    net::SocketAddr,
    sync::Arc,
};
use thiserror::Error;
use tokio::sync::Mutex;

/// Shared application state.
#[derive(Clone, Default)]
struct AppState {
    products: Arc<Mutex<Vec<Product>>>,
}

/// Domain model.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
struct Product {
    id: u32,
    name: String,
    price_cents: u32,
}

/// Payload for creating a product (client‑side type).
#[derive(Debug, Deserialize)]
struct CreateProduct {
    name: String,
    price_cents: u32,
}

/// Uniform error type returned by every handler.
#[derive(Debug, Error)]
enum AppError {
    #[error("not found")]
    NotFound,
    #[error("bad request: {0}")]
    BadRequest(String),
    #[error(transparent)]
    Other(#[from] anyhow::Error),
}

/// Convert `AppError` → HTTP response.
impl IntoResponse for AppError {
    fn into_response(self) -> axum::response::Response {
        let (status, error_message) = match self {
            AppError::NotFound => (StatusCode::NOT_FOUND, self.to_string()),
            AppError::BadRequest(_) => (StatusCode::UNPROCESSABLE_ENTITY, self.to_string()),
            AppError::Other(_) => (StatusCode::INTERNAL_SERVER_ERROR, "internal server error".into()),
        };
        let body = Json(json!({ "error": error_message }));
        (status, body).into_response()
    }
}

/// List all products.
///
/// GET /products
async fn list_products(State(state): State<AppState>) -> Result<Json<Vec<Product>>, AppError> {
    let guard = state.products.lock().await;
    // Clone is cheap because `Product` is small.
    Ok(Json(guard.clone()))
}

/// Get a single product by `id`.
///
/// GET /products/:id
async fn get_product(
    State(state): State<AppState>,
    Path(id): Path<u32>,
) -> Result<Json<Product>, AppError> {
    let guard = state.products.lock().await;
    guard
        .iter()
        .find(|p| p.id == id)
        .cloned()
        .map(Json)
        .ok_or(AppError::NotFound)
}

/// Create a new product.
///
/// POST /products
async fn create_product(
    State(state): State<AppState>,
    Json(payload): Json<CreateProduct>,
) -> Result<impl IntoResponse, AppError> {
    // Basic validation (could be richer).
    if payload.name.trim().is_empty() {
        return Err(AppError::BadRequest("name cannot be empty".into()));
    }

    let mut guard = state.products.lock().await;

    // Determine next id – simple max+1 logic.
    let next_id = guard.iter().map(|p| p.id).max().unwrap_or(0) + 1;

    let product = Product {
        id: next_id,
        name: payload.name,
        price_cents: payload.price_cents,
    };
    guard.push(product.clone());

    // 201 Created
    Ok((StatusCode::CREATED, Json(product)))
}

/// Build the Axum router with all routes.
fn app(state: AppState) -> Router {
    Router::new()
        .route("/products", get(list_products).post(create_product))
        .route("/products/:id", get(get_product))
        .with_state(state)
}

#[tokio::main]
async fn main() {
    // Initialise empty state.
    let state = AppState::default();

    // Bind to a local address.
    let addr = SocketAddr::from(([127, 0, 0, 1], 8080));
    println!("listening on {}", addr);

    // Use Tokio's TcpListener together with `axum::serve` (axum 0.7 API).
    let listener = tokio::net::TcpListener::bind(addr)
        .await
        .expect("failed to bind address");

    axum::serve(listener, app(state)).await.expect("server error");
}

/* ===================== TESTS ===================== */

#[cfg(test)]
mod tests {
    use super::*;
    use axum::body::Body;
    use http::{Request, StatusCode};
    use tower::ServiceExt; // for `oneshot`

    fn test_router() -> Router {
        // each test gets its own isolated state
        let state = AppState::default();
        app(state)
    }

    #[tokio::test]
    async fn list_returns_empty_array_initially() {
        let router = test_router();

        let response = router
            .oneshot(
                Request::builder()
                    .uri("/products")
                    .method(Method::GET)
                    .body(Body::empty())
                    .unwrap(),
            )
            .await;

        assert_eq!(response.status(), StatusCode::OK);
        let body = hyper::body::to_bytes(response.into_body()).await.unwrap();
        let products: Vec<Product> = serde_json::from_slice(&body).unwrap();
        assert!(products.is_empty());
    }

    #[tokio::test]
    async fn create_and_get_product() {
        let router = test_router();

        // ---- Create ----
        let new = CreateProduct {
            name: "Widget".into(),
            price_cents: 1999,
        };
        let create_req = Request::builder()
            .uri("/products")
            .method(Method::POST)
            .header(http::header::CONTENT_TYPE, "application/json")
            .body(Body::from(serde_json::to_string(&new).unwrap()))
            .unwrap();

        let create_resp = router.clone().oneshot(create_req).await;
        assert_eq!(create_resp.status(), StatusCode::CREATED);
        let body = hyper::body::to_bytes(create_resp.into_body()).await.unwrap();
        let created: Product = serde_json::from_slice(&body).unwrap();
        assert_eq!(created.id, 1);
        assert_eq!(created.name, "Widget");
        assert_eq!(created.price_cents, 1999);

        // ---- Get ----
        let get_req = Request::builder()
            .uri(format!("/products/{}", created.id))
            .method(Method::GET)
            .body(Body::empty())
            .unwrap();

        let get_resp = router.oneshot(get_req).await;
        assert_eq!(get_resp.status(), StatusCode::OK);
        let body = hyper::body::to_bytes(get_resp.into_body()).await.unwrap();
        let fetched: Product = serde_json::from_slice(&body).unwrap();
        assert_eq!(fetched, created);
    }

    #[tokio::test]
    async fn get_nonexistent_returns_404() {
        let router = test_router();

        let req = Request::builder()
            .uri("/products/999")
            .method(Method::GET)
            .body(Body::empty())
            .unwrap();

        let resp = router.oneshot(req).await;
        assert_eq!(resp.status(), StatusCode::NOT_FOUND);
        let body = hyper::body::to_bytes(resp.into_body()).await.unwrap();
        let err: serde_json::Value = serde_json::from_slice(&body).unwrap();
        assert_eq!(err["error"], "not found");
    }
}
```