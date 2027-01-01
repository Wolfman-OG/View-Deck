# Viewdeck build plan

## Design

Electron app based on VacuumTube 2.1.3. `src/index.js` opens `youtube.com/tv`
as a TV app; `src/preload/` adds to the page; `src/menu.js` adds Viewdeck's menu,
themes, touch mode and Esc handling.

Changed from VacuumTube: name and icon, menu bar, themes, help, touch mode;
removed ad blocking, SponsorBlock and the auto-updater.

## To test on a real computer

- [ ] Video plays; code sign-in works and survives a restart
- [ ] Arrow keys, F11, Esc
- [ ] Windows installer
- [ ] Touchscreen laptop
