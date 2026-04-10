# Copyright 2024 Google, LLC.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# [START cloudrun_helloworld_dockerfile]
# [START run_helloworld_dockerfile]

# Use the official lightweight Python image.
# https://hub.docker.com/_/python

FROM python:3.11-slim
EXPOSE 8080
WORKDIR /app

# Set the DEBIAN_FRONTEND to noninteractive to suppress warnings during apt-get install.
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies required by Python packages like opencv-python.
# This prevents build errors during `pip install`.
RUN apt-get update && apt-get install -y \
    build-essential \
    libglib2.0-0 \
    ffmpeg \
    libgl1 \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# Copy only the requirements file first to leverage Docker's layer caching.
# This is the most significant optimization for build time and disk space.
COPY requirements.txt ./

# Install Python dependencies. This layer will only be rebuilt if requirements.txt changes.
RUN pip install --no-cache-dir -r requirements.txt

# Now, copy the rest of the application code.
# This layer will be rebuilt on any code change, but it's much smaller.
COPY . ./

# Run the Gunicorn web server, a production-ready WSGI server for Python.
# It will serve your Django application defined in 'app.wsgi:application'.
# We bind to 0.0.0.0:8080, which Cloud Run expects.
ENTRYPOINT ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "app.wsgi:application"]
