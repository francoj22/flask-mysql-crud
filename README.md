# Flask MySQL CRUD API

A RESTful CRUD API built with **Flask**, **Flask-SQLAlchemy**, and **Marshmallow**, backed by **MySQL 8.0** and orchestrated with **Docker Compose** and **`uv`**.

## Prerequisites

- Docker & Docker Compose
- `uv` (optional, for local Python dependency management)

## Project Structure

```text
flask-mysql-crud/
├── app.py
├── pyproject.toml
├── uv.lock
├── .dockerignore
├── .gitignore
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Getting Started

1. **Build and start the containers:**
   ```bash
   docker compose up -d --build
   ```

2. **Verify both services (`flask-crud-api` and `flask-mysql`) are running:**
   ```bash
   docker ps
   ```

3. **Stop the containers:**
   ```bash
   docker compose down
   ```


## Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `MYSQL_HOST` | `mysql` | Docker service hostname for MySQL |
| `MYSQL_USER` | `root` | MySQL database user |
| `MYSQL_PASSWORD` | `rootpass` | MySQL database password |
| `MYSQL_DATABASE` | `studentdb` | Target MySQL database name |

## Endpoints Overview

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/items` | Create a new item |
| `GET` | `/items` | Retrieve all items |
| `GET` | `/items/<id>` | Retrieve a single item by ID |
| `GET` | `/items/exists/<name>` | Check if an item exists by name |
| `PATCH` | `/items/<id>` | Partially update an item |
| `PATCH` | `/items/mark-sold` | Mark a list of items as `"sold"` |
| `DELETE` | `/items/<id>` | Delete an item by ID |

## API Usage Examples

### Create an Item
```bash
curl -X POST http://localhost:5001/items \
  -H "Content-Type: application/json" \
  -d '{"name": "Keyboard", "description": "Mechanical"}'
```

### Read All Items
```bash
curl http://localhost:5001/items
```

### Read One Item
```bash
curl http://localhost:5001/items/1
```

### Check If an Item Exists
```bash
curl http://localhost:5001/items/exists/Keyboard
```

### Partial Update
```bash
curl -X PATCH http://localhost:5001/items/1 \
  -H "Content-Type: application/json" \
  -d '{"description": "Wireless Mechanical"}'
```

### Bulk Mark Items as Sold
Checks a list of item names in the database and updates matching records to `status: "sold"`:
```bash
curl -i -X PATCH http://localhost:5001/items/mark-sold \
  -H "Content-Type: application/json" \
  -d '{"names": ["Keyboard", "Mouse", "Monitor"]}'
```

### Delete an Item
```bash
curl -X DELETE http://localhost:5001/items/1
```

## Database & Container Utilities

- **View Flask application logs:**
  ```bash
  docker compose logs -f flask-app
  ```
- **Open an interactive MySQL shell:**
  ```bash docker exec -it flask-mysql mysql -u root -prootpass studentdb
  ```
- **Select items from studentdb:**
  ```docker exec -it flask-mysql mysql -u root -prootpass studentdb -e "select * from items;"
  ```# flask-mysql-crud
