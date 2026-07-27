FROM nginx:alpine

# Remove default nginx static page & config
RUN rm /etc/nginx/conf.d/default.conf

# Copy custom reverse proxy config
COPY default.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
