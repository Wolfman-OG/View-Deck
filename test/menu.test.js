// Copyright (c) 2026-2027 O'niel Cole <oniel_cole@yahoo.com> (https://github.com/Wolfman-OG/View-Deck)
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
const test = require('node:test')
const assert = require('node:assert')
const Module = require('module')

const load = Module._load
Module._load = function (request, ...rest) {
    return request === 'electron' ? {} : load.call(this, request, ...rest);
}
const { touchMode } = require('../src/menu')

test('touch mode follows the two touch settings', () => {
    assert.equal(touchMode({ touch_overlay: true, touch_always: false }), 'auto')
    assert.equal(touchMode({ touch_overlay: true, touch_always: true }), 'on')
    assert.equal(touchMode({ touch_overlay: false, touch_always: false }), 'off')
})
