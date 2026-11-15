```rust
use axum::{
    extract::{Path, State},
    http::StatusCode,
    routing::get,
    Json, Router,
};
use serde::{Deserialize, Serialize};
use std::sync::{Arc, Mutex};

#[derive(Debug, Clone, Serialize, Deserialize)]
struct Task {
    id: u32,
    title: String,
    done: bool,
}

#[derive(Debug, Deserialize)]
struct CreateTask {
    title: String,
}

#[derive(Debug, Serialize)]
struct ErrorResponse {
    error: String,
}

#[derive(Clone)]
struct AppState {
    tasks: Arc<Mutex<Vec<Task>>>,
}

type ApiError = (StatusCode, Json<ErrorResponse>);

fn internal_error() -> ApiError {
    (
        StatusCode::INTERNAL_SERVER_ERROR,
        Json(ErrorResponse {
            error: "internal server error".to_string(),
        }),
    )
}

fn not_found(id: u32) -> ApiError {
    (
        StatusCode::NOT_FOUND,
        Json(ErrorResponse {
            error: format!("task with id {id} not found"),
        }),
    )
}

async fn list_tasks(State(state): State<AppState>) -> Result<Json<Vec<Task>>, ApiError> {
    let tasks = state.tasks.lock().map_err(|_| internal_error())?;
    Ok(Json(tasks.clone()))
}

async fn create_task(
    State(state): State<AppState>,
    Json(payload): Json<CreateTask>,
) -> Result<Json<Task>, ApiError> {
    let mut tasks = state.tasks.lock().map_err(|_| internal_error())?;

    let max_id = tasks.iter().map(|task| task.id).max();
    let next_id = match max_id {
        Some(id) => id.checked_add(1).ok_or_else(internal_error)?,
        None => 1,
    };

    let task = Task {
        id: next_id,
        title: payload.title,
        done: false,
    };

    tasks.push(task.clone());
    Ok(Json(task))
}

async fn get_task(
    State(state): State<AppState>,
    Path(id): Path<u32>,
) -> Result<Json<Task>, ApiError> {
    let tasks = state.tasks.lock().map_err(|_| internal_error())?;

    match tasks.iter().find(|task| task.id == id) {
        Some(task) => Ok(Json(task.clone())),
        None => Err(not_found(id)),
    }
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let state = AppState {
        tasks: Arc::new(Mutex::new(Vec::new())),
    };

    let app = Router::new()
        .route("/api/tasks", get(list_tasks).post(create_task))
        .route("/api/tasks/:id", get(get_task))
        .with_state(state);

    let listener = tokio::net::TcpListener::bind("127.0.0.1:8080").await?;
    axum::serve(listener, app).await?;

    Ok(())
}
```