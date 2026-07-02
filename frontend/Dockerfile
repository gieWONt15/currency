FROM node:18-alpine

WORKDIR /app

# Instalacja przeglądarki do testów automatycznych (Headless Chrome)
RUN apk add --no-cache chromium
ENV CHROME_BIN=/usr/bin/chromium-browser

RUN npm install -g @angular/cli@16

EXPOSE 4200

CMD npm install && ng serve --host 0.0.0.0