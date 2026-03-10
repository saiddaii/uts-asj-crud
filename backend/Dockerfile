FROM node:18

WORKDIR /app

RUN npm init -y
RUN npm install express axios cors

COPY server.js .

CMD ["node","server.js"]
