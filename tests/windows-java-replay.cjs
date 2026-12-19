// Launch only the upstream java.ts fixture through the current Node executable.
// The CLI spawns a separate worker, so the preload must follow its child processes.
const childProcess = require("node:child_process");
const { syncBuiltinESMExports } = require("node:module");
const spawn = childProcess.spawn;

childProcess.spawn = function (file, args, options) {
  if (process.env.STATECHART_REPLAY && file === process.env.JAVA) {
    return spawn(process.execPath, [file, ...args], options);
  }
  return spawn(file, args, options);
};
syncBuiltinESMExports();
