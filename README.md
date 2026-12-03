# ECBS-5147-DE1-streamlit-s3-upload

Uploads files to an S3 bucket, lists them and deletes them, behind a login.

- Pick a bucket from the dropdown
- Upload a file (the file name is the key)
- See the files in the bucket: name, size in bytes, last modified
- Delete a file
- AWS errors are shown with `st.error()`
- "Under the hood" shows every AWS call (`list_buckets`, `put_object`, `list_objects_v2`, `delete_object`)
  with its request ID, latency and estimated cost

## Configure

Create a `.env` file (it's in `.gitignore`, never commit it):

```
APP_USERNAME="admin"
APP_PASSWORD="choose-a-password"
AWS_ACCESS_KEY_ID="..."
AWS_SECRET_ACCESS_KEY="..."
AWS_DEFAULT_REGION="eu-west-1"
```

## Run locally

```
uv run --env-file .env streamlit run streamlit_app.py
```

Then open http://localhost:8501 and log in with `APP_USERNAME` and `APP_PASSWORD`.

## Deploy to Streamlit Community Cloud

Create the app from this repository on [share.streamlit.io](https://share.streamlit.io) (Python
3.13 under *Advanced settings*), and paste the content of your `.env` under *Secrets*. Streamlit
turns these into environment variables.

## Costs

Estimated request prices for S3 Standard in eu-west-1 ([S3 pricing](https://aws.amazon.com/s3/pricing/)):

| Request | Price |
| --- | --- |
| `list_buckets`, `list_objects_v2` (LIST) | $0.005 per 1,000 |
| `put_object` (PUT) | $0.005 per 1,000 |
| `delete_object` (DELETE) | free |
