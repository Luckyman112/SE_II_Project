# Trust Boundary: Task Files

- **Owner:** Aleksandrs Ahilcenoks (backend)
- **Issue:** #37

## Where the boundary is

A task file is plain JSON on the user's disk. Anyone can edit, damage or replace it, so everything read from it is untrusted until `FileStorageManager.load` has checked it. After that, the rest of the application may rely on the types.

## What is checked

| Content | Rule |
|---|---|
| File | valid UTF-8 JSON containing a list |
| Every task | an object with a known `type` |
| `title` | text |
| `priority`, `interval_days` | whole number (`true`/`false` is not a number) |
| `is_completed` | `true` or `false` |
| `due_date`, `next_run` | real dates in the saved format |
| `id` | not an error: a missing, invalid or duplicate ID is replaced with a new one (D5) |

The first problem stops the load with a `DataFileError` naming the task. Loading is all-or-nothing: the tasks already in memory stay unchanged. The CLI shows the message and returns to the menu.

## Deliberate choices

- **Unknown `type` is an error.** It used to be skipped silently, so saving afterwards lost the task.
- **Empty titles and priorities below 1 still load.** The create menu accepts them, so such files exist. Refusing them would lock users out of their own data. Stricter rules apply when a task is edited (ADR 001).
- **Unknown extra fields are ignored**, so a newer version can add optional fields.

## Not covered

- File size is not limited.
- Files are not signed or encrypted: a valid file with changed values is accepted.
- Wrong input in the create menu (D1) is a separate defect.
