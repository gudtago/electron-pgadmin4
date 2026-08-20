const fs = require('fs');
const path = require('path');

module.exports = async function(context) {
  const appOutDir = context.appOutDir;
  const resourcesDir = path.join(appOutDir, 'resources', 'pgadmin');
  const exeName = 'pgadmin4-desktop';
  const exePath = path.join(resourcesDir, exeName);
  try {
    if (fs.existsSync(exePath)) {
      fs.chmodSync(exePath, 0o755);
      console.log('Made pgadmin executable:', exePath);
    } else {
      console.warn('pgadmin executable not found at', exePath);
    }
  } catch (e) {
    console.warn('afterPack chmod failed', e);
  }
};
