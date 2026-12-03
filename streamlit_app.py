import os
import time
from datetime import datetime

import boto3
import streamlit as st
from botocore.exceptions import BotoCoreError, ClientError

# Estimated price per request in USD (S3 Standard in eu-west-1: $0.005 per 1,000 PUT and LIST requests,
# DELETE requests are free)
PRICES = {
    "list_buckets": 0.005 / 1000,
    "put_object": 0.005 / 1000,
    "list_objects_v2": 0.005 / 1000,
    "delete_object": 0.0,
}

# What the app did behind the scenes while drawing the page
under_the_hood = []


def add_under_the_hood(timestamp, service, event, comment):
    under_the_hood.append({"Time": timestamp, "Service": service, "Event": event, "Comment": comment})


def display_under_the_hood():
    with st.expander("Under the hood"):
        st.dataframe(under_the_hood, hide_index=True)


st.set_page_config(page_title="My S3 buckets", page_icon="🪣")
st.title("🪣 My S3 buckets")

# Stop with an error if an environment variable is missing
required = ["APP_USERNAME", "APP_PASSWORD", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_DEFAULT_REGION"]
missing = [name for name in required if not os.environ.get(name)]
if missing:
    st.error(f"Missing environment variables: {', '.join(missing)}")
    st.stop()

# Log in with the username and password from the environment variables
username = st.text_input("Username")
password = st.text_input("Password", type="password")
if username != os.environ["APP_USERNAME"] or password != os.environ["APP_PASSWORD"]:
    st.stop()

# boto3 reads AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY and AWS_DEFAULT_REGION from the environment
try:
    s3 = boto3.client("s3")
    start = time.perf_counter()
    response = s3.list_buckets()
    latency_ms = (time.perf_counter() - start) * 1000
    est_cost = PRICES["list_buckets"]
    add_under_the_hood(
        datetime.now(), "s3", "list_buckets",
        f"request ID {response['ResponseMetadata']['RequestId']}, {latency_ms:.0f} ms, ~${est_cost:.6f}",
    )
except (ClientError, BotoCoreError) as e:
    st.error(f"Could not list the buckets: {e}")
    st.stop()

buckets = response["Buckets"]
st.metric("Buckets", len(buckets))

# Pick a bucket
bucket = st.selectbox("Bucket", [bucket["Name"] for bucket in buckets])

# Upload a file, using the file's name as the key
st.subheader("Upload a file")
uploaded_file = st.file_uploader("Choose a file")
if st.button("Upload") and uploaded_file is not None:
    try:
        start = time.perf_counter()
        response = s3.put_object(Bucket=bucket, Key=uploaded_file.name, Body=uploaded_file.getvalue())
        latency_ms = (time.perf_counter() - start) * 1000
        est_cost = PRICES["put_object"]
        add_under_the_hood(
            datetime.now(), "s3", "put_object",
            f"request ID {response['ResponseMetadata']['RequestId']}, {latency_ms:.0f} ms, ~${est_cost:.6f}",
        )
        st.success(f"Uploaded {uploaded_file.name} to {bucket}")
    except (ClientError, BotoCoreError) as e:
        st.error(f"Could not upload the file: {e}")

# List the files in the selected bucket
st.subheader("Files")
# The table goes here; we fill it in below, after a possible delete, so a deleted file disappears from it
files_area = st.container()


def list_files():
    try:
        start = time.perf_counter()
        response = s3.list_objects_v2(Bucket=bucket)
        latency_ms = (time.perf_counter() - start) * 1000
        est_cost = PRICES["list_objects_v2"]
        add_under_the_hood(
            datetime.now(), "s3", "list_objects_v2",
            f"request ID {response['ResponseMetadata']['RequestId']}, {latency_ms:.0f} ms, ~${est_cost:.6f}",
        )
    except (ClientError, BotoCoreError) as e:
        st.error(f"Could not list the files: {e}")
        return []
    # An empty bucket has no "Contents" key at all
    return response.get("Contents", [])


files = list_files()

# Delete a file
if files:
    file_to_delete = st.selectbox("File to delete", [file["Key"] for file in files])
    if st.button("Delete"):
        try:
            start = time.perf_counter()
            response = s3.delete_object(Bucket=bucket, Key=file_to_delete)
            latency_ms = (time.perf_counter() - start) * 1000
            est_cost = PRICES["delete_object"]
            add_under_the_hood(
                datetime.now(), "s3", "delete_object",
                f"request ID {response['ResponseMetadata']['RequestId']}, {latency_ms:.0f} ms, ~${est_cost:.6f}",
            )
            st.success(f"Deleted {file_to_delete} from {bucket}")
            files = list_files()
        except (ClientError, BotoCoreError) as e:
            st.error(f"Could not delete the file: {e}")

with files_area:
    if not files:
        st.info("This bucket is empty.")
    else:
        st.dataframe(
            [{"Name": file["Key"], "Size (bytes)": file["Size"], "Last modified": file["LastModified"]} for file in files],
            hide_index=True,
            column_config={"Last modified": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm:ss")},
        )

display_under_the_hood()
