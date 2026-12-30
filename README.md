# Travel packages

React UI + Flask API + MongoDB. Click a city on the home page to open its package list.

## Needed

- Python 3.10 or newer
- Node.js 22.12 or newer
- MongoDB Community Server running on this computer, or a MongoDB Atlas connection string

## Run it (Windows)

**Terminal 1: backend**

```bat
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed.py
python app.py
```

`seed.py` adds 18 sample packages and prints a demo login. The API runs on http://127.0.0.1:5000.
On Linux, use `python3` and activate with `source venv/bin/activate`; the rest is the same.

**Terminal 2: frontend**

```bat
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

The first run creates `backend/.env` with a random `JWT_SECRET`. To use Atlas, set `MONGO_URI` in that file.

## APIs

| # | API | Method and path | Token |
|---|-----|-----------------|-------|
| 1 | Register | `POST /api/auth/register` | no |
| 2 | Login, returns a JWT | `POST /api/auth/login` | no |
| 3 | Create package | `POST /api/packages` | yes |
| 4 | Get packages by city | `GET /api/packages?city_name=Singapore` | no |
| 5 | Update package | `PUT /api/packages/<id>` | yes, creator only |
| 6 | Delete package | `DELETE /api/packages/<id>` | yes, creator only |

For APIs marked "yes", send the header `Authorization: Bearer <token>`. Tokens last 24 hours.
Without `city_name`, API 4 returns every package; the home page uses this to build its city list.

Register body:

```json
{ "name": "Asha", "email": "asha@example.com", "password": "password123" }
```

Login body:

```json
{ "email": "asha@example.com", "password": "password123" }
```

Create body (for update, send only the fields that change):

```json
{
  "package_name": "City Lights",
  "city_name": "Singapore",
  "package_price": 25000,
  "package_total_days": 4,
  "package_category": "Family",
  "package_image": "https://example.com/photo.jpg"
}
```

To upload an image instead of a link, send `multipart/form-data` with the file in `package_image`
(PNG, JPG or WebP, under 5 MB). Categories: Family, Couple, Friends, Solo.

## Where things are

```
backend/app.py         starts the API
backend/auth.py        register, login, token check
backend/packages.py    create, list, update, delete
backend/seed.py        sample data
backend/tests/         run with: python -m pytest
frontend/src/api.js    every call to the backend
frontend/src/pages/    Home, CityPackages, Login, Register, PackageForm
```

`python app.py` starts Flask's development server. Use a production server such as Waitress when you host it.
