import pages from './pages.json' with { type: 'json' };
import { io } from "https://cdn.socket.io/4.8.4/socket.io.esm.min.js";

const container = document.querySelector(".container")
const socket = io();

socket.on("connect", () => {
  console.log(socket.id);
});

socket.on("disconnect", () => {
  console.log(socket.id);
});

socket.on("platform", (data) => {
    console.log(data)
    container.innerHTML = pages[data.toLowerCase()]
})

