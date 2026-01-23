# Use alpine for a smaller footprint; it includes envsubst
FROM nginx:alpine

# Install bash as the default alpine shell is sh
RUN apk add --no-cache bash

COPY html/ /usr/share/nginx/html/

COPY default.conf /etc/nginx/conf.d/default.conf
