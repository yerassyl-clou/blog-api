# Blog API

Django course project for a blog.

![Database diagram](docs/erd.png)

## Seed Data

`python3 manage.py seed` creates demo data for users, posts, comments, tags, and categories.

### Available options

```bash
--users       Number of users to create.
--posts       Number of posts to create.
--comments    Number of comments to create.
--clear       Clear existing demo data before generating new data.
```

## Admin screenshots

#### Dashboard

![Dashboard](docs/screenshots/dashboard.png)

#### Post edit page

![Post_edit_page](docs/screenshots/post_edit_page.png)

#### Post list with filters open

![Post list with filters open](docs/screenshots/post_list_with_filters_open.png)

#### Users list

![Users list](docs/screenshots/user_list.png)

## Querries

`python3 manage.py querries` runs SQL queries on the Blog API's data.

```bash
--number    Specify the query number to execute.
--sql       Display the actual SQL query.
```

## API

Base URL: 'http://127.0.0.1:8000'

### Authentications endpoints

| Method  | Endpoint                       | Access    |
| ------- | ------------------------------ | --------- |
| `POST`  | `/api/auths/v1/users/register` | everyone  |
| `POST`  | `/api/auths/v1/users/login`    | everyone  |
| `POST`  | `/api/auths/v1/token/refresh`  | everyone  |
| `GET`   | `/api/auths/v1/users/me`       | logged in |
| `PATCH` | `/api/auths/v1/users/me`       | logged in |

### Blog Endpoints

| Method   | URL                                | Who                 |
| -------- | ---------------------------------- | ------------------- |
| `GET`    | `/api/blog/v1/categories`          | everyone            |
| `GET`    | `/api/blog/v1/tags`                | everyone            |
| `GET`    | `/api/blog/v1/posts`               | everyone            |
| `POST`   | `/api/blog/v1/posts`               | logged in           |
| `GET`    | `/api/blog/v1/posts/<id>`          | everyone            |
| `PATCH`  | `/api/blog/v1/posts/<id>`          | the author          |
| `DELETE` | `/api/blog/v1/posts/<id>`          | the author or staff |
| `GET`    | `/api/blog/v1/posts/<id>/comments` | everyone            |
| `POST`   | `/api/blog/v1/posts/<id>/comments` | logged in           |

### Redis

Categories and tags are cached for 10 minutes.
The first request reads data from db, and next requests use the cache.

### Celery

When user comments on another user's post, celery sends a notification email to the post author
