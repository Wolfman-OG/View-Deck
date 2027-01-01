// Changes Copyright (c) 2026-2027 O'niel Cole <oniel_cole@yahoo.com> (https://github.com/Wolfman-OG/View-Deck)
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Original: VacuumTube, Copyright (c) 2025-2026 shy, MIT License (see NOTICE)
//about page, opened from the header's "?" button

const fs = require('fs')
const path = require('path')
const { shell } = require('electron')
const package = require('../../../../../package.json')

const iconPath = path.join(__dirname, '../../../../../assets/icon.png')
const iconDataUrl = `data:image/png;base64,${fs.readFileSync(iconPath).toString('base64')}`

module.exports = {
    id: 'about',

    icon: iconDataUrl,
    title: 'Viewdeck',
    crumb: (locale) => locale.about.title,
    description: () => "Copyright (c) 2026-2027 O'niel Cole. Based on VacuumTube by shy (MIT). Not made or endorsed by YouTube or Google.",
    badge: () => package.version,

    sections: () => [
        {
            rows: [
                { type: 'button', title: 'Viewdeck on GitHub', run: () => shell.openExternal(package.homepage) }
            ]
        }
    ]
}
