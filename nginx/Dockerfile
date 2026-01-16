# Use alpine for a smaller footprint; it includes envsubst
FROM nginx:alpine

# Install bash as the default alpine shell is sh
RUN apk add --no-cache bash

# 1. Copy your custom Nginx configuration
# This should be the file we discussed containing the 'location /clients/' logic
COPY default.conf /etc/nginx/conf.d/default.conf

# 2. Copy the folder containing all client subfolders
# Assuming your local folder is named 'html-assets'
COPY html-assets /usr/share/nginx/html/clients

# 3. Handle runtime variables (like your EPOCH for cache busting)
# We use a loop if you want to inject the EPOCH into every client's index.html
CMD /bin/bash -c " \
    export EPOCH=$(date +%s); \
    find /usr/share/nginx/html/clients -name 'index.html' -exec bash -c 'envsubst < \"\$1\" > \"\$1.tmp\" && mv \"\$1.tmp\" \"\$1\"' -- {} \;; \
    nginx -g 'daemon off;' \
    "