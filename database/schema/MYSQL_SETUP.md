# MySQL 8 Setup & Migration Guide – InsureTech

InsureTech uses **SQLite** by default for zero-config local development and supports **MySQL 8.x** for full relational deployment.

## 1. Create Database & Dedicated User

```sql
CREATE DATABASE insuretech_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'insuretech_user'@'localhost' IDENTIFIED BY '<strong-local-password>';
GRANT ALL PRIVILEGES ON insuretech_db.* TO 'insuretech_user'@'localhost';
FLUSH PRIVILEGES;
```

## 2. Configure `backend/.env`

```env
DB_ENGINE=mysql
DB_NAME=insuretech_db
DB_USER=insuretech_user
DB_PASSWORD=<strong-local-password>
DB_HOST=127.0.0.1
DB_PORT=3306
```

## 3. Install MySQL Driver & Apply Schema

```bash
pip install PyMySQL
# Or: pip install mysqlclient
python manage.py migrate
python manage.py seed_data
```

> Reference DDL for manual inspection is maintained in `database/schema/schema.sql`.
