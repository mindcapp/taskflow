CREATE TRIGGER IF NOT EXISTS trg_tasks_updated_at
AFTER UPDATE OF title, status, project_id ON tasks
FOR EACH ROW
BEGIN
    UPDATE tasks SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;
