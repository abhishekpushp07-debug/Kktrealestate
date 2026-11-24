import React from "react";
import ReactDOM from "react-dom/client";
import "@/index.css";
import App from "@/App";
import { installStackLabels } from "@/lib/stackLabels";
import { installSpeed } from "@/lib/speed";

installStackLabels();
installSpeed();

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
