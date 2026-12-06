const { spawn } = require("child_process");
const path = require("path");

const root = __dirname;
const backend = spawn("python", ["-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"], {
  cwd: path.join(root, "backend"),
  stdio: "inherit",
  shell: true
});
const frontend = spawn("npm", ["run", "dev", "--", "--host", "0.0.0.0"], {
  cwd: path.join(root, "frontend"),
  stdio: "inherit",
  shell: true
});
const stop = () => {
  backend.kill();
  frontend.kill();
  process.exit();
};
process.on("SIGINT", stop);
process.on("SIGTERM", stop);
