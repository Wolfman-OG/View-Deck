// Copyright (c) 2026-2027 O'niel Cole <oniel_cole@yahoo.com> (https://github.com/Wolfman-OG/View-Deck)
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
//the menu bar: accounts, theme, touch mode, full screen and help

const electron = require('electron')
const path = require('path')
const package = require('../package.json')

const signInUrl = 'https://yt.be/activate'

let options = null;
let helpWindow = null;

function choices(key, current, list) {
    return list.map(([ label, value, changes ]) => ({
        label,
        type: 'radio',
        checked: current === value,
        click: () => options.setConfig(changes || { [key]: value })
    }));
}

function touchMode(config) {
    if (!config.touch_overlay) return 'off';
    return config.touch_always ? 'on' : 'auto';
}

function showHelp() {
    if (helpWindow) return helpWindow.focus();

    helpWindow = new electron.BrowserWindow({
        width: 760,
        height: 640,
        title: 'Viewdeck help',
        autoHideMenuBar: true,
        webPreferences: { sandbox: true }
    })
    helpWindow.removeMenu()
    helpWindow.loadFile(path.join(__dirname, 'help/help.html'))
    helpWindow.on('closed', () => helpWindow = null)
}

function showAbout() {
    electron.dialog.showMessageBox(options.window, {
        title: 'About Viewdeck',
        message: `Viewdeck ${package.version}`,
        detail: "Copyright (c) 2026-2027 O'niel Cole.\nFree for noncommercial use (PolyForm Noncommercial 1.0.0). For commercial use, contact oniel_cole@yahoo.com.\n\nBased on VacuumTube, Copyright (c) 2025-2026 shy (MIT License).\nAn unofficial app, not made or endorsed by YouTube or Google."
    })
}

function template() {
    const config = options.getConfig()
    const { window } = options;

    return [
        {
            label: '&Account',
            submenu: [
                { label: 'Open the sign-in code page in my browser', click: () => electron.shell.openExternal(signInUrl) },
                { label: 'Start as guest', type: 'checkbox', checked: config.default_guest_mode, click: (item) => options.setConfig({ default_guest_mode: item.checked }) }
            ]
        },
        {
            label: '&View',
            submenu: [
                { label: 'Full screen', accelerator: 'F11', click: () => window.setFullScreen(!window.isFullScreen()) },
                { label: 'Settings (Ctrl+O)', click: () => window.webContents.executeJavaScript('window.vtToggleSettingsOverlay?.()') },
                { label: 'Reload', accelerator: 'F5', click: () => window.webContents.reload() },
                { type: 'separator' },
                ...choices('theme', config.theme, [ [ 'Dark theme', 'dark' ], [ 'Light theme', 'light' ], [ 'System theme', 'system' ] ]),
                {
                    label: 'Touch mode',
                    submenu: choices('touch', touchMode(config), [
                        [ 'Automatic', 'auto', { touch_overlay: true, touch_always: false } ],
                        [ 'On', 'on', { touch_overlay: true, touch_always: true } ],
                        [ 'Off', 'off', { touch_overlay: false, touch_always: false } ]
                    ])
                }
            ]
        },
        {
            label: '&Help',
            submenu: [
                { label: 'Help', accelerator: 'F1', click: showHelp },
                { label: 'About', click: showAbout }
            ]
        }
    ];
}

//rebuilds the menu so its ticks match the settings, which can also change in the ctrl+o overlay
function refresh() {
    if (!options || options.window.isDestroyed()) return;

    electron.nativeTheme.themeSource = [ 'dark', 'light', 'system' ].includes(options.getConfig().theme) ? options.getConfig().theme : 'dark'
    electron.Menu.setApplicationMenu(electron.Menu.buildFromTemplate(template()))
    //the menu stays hidden until alt is pressed: a visible bar makes youtube's 16:9 screen too short
    options.window.setAutoHideMenuBar(true)
    options.window.setMenuBarVisibility(false)
}

function attach(next) {
    options = next;
    const { window } = options;

    window.on('enter-full-screen', () => window.setMenuBarVisibility(false))
    window.on('leave-full-screen', () => window.setMenuBarVisibility(false))

    //esc leaves full screen. outside full screen it reaches youtube as "back"
    window.webContents.on('before-input-event', (event, input) => {
        if (input.type === 'keyDown' && input.key === 'Escape' && window.isFullScreen()) {
            event.preventDefault()
            window.setFullScreen(false)
        }
    })

    refresh()
}

module.exports = { attach, refresh, touchMode }
