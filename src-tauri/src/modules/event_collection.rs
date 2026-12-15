//! Local audit event collection is persisted for explicit user actions only.

use rusqlite::Transaction;
use uuid::Uuid;

use crate::{error::AppError, models::AuditEvent};

pub fn record_project_import(
    transaction: &Transaction<'_>,
    project_id: &str,
    occurred_at: &str,
) -> Result<AuditEvent, AppError> {
    let event = AuditEvent {
        id: Uuid::new_v4().to_string(),
        category: "project".to_owned(),
        action: "imported".to_owned(),
        subject_id: Some(project_id.to_owned()),
        occurred_at: occurred_at.to_owned(),
    };
    transaction.execute(
        "INSERT INTO audit_events(id, category, action, subject_id, occurred_at) VALUES (?1, ?2, ?3, ?4, ?5)",
        (
            &event.id,
            &event.category,
            &event.action,
            &event.subject_id,
            &event.occurred_at,
        ),
    )?;
    Ok(event)
}
