// Copies the web app (../index.html) into www/ so Capacitor can bundle it.
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const www = path.join(root, 'www');
fs.mkdirSync(www, { recursive: true });
fs.copyFileSync(path.join(root, '..', 'index.html'), path.join(www, 'index.html'));
const icon = path.join(root, '..', 'icon-180.png');
if (fs.existsSync(icon)) fs.copyFileSync(icon, path.join(www, 'icon-180.png'));
console.log('Copied web app into app/www');
