// Added to youtube.com pages before they load.
// Parts are adapted from VacuumTube, MIT License, Copyright (c) 2025-2026 shy.
(() => {
    if (!/(^|\.)youtube\.com$/.test(location.hostname)) return;
    const options = __OPTIONS__;

    // Sign in with a code on a phone or computer. TV "direct sign-in" needs
    // hardware support that a desktop does not have.
    const flags = { enable_direct_sign_in: false };
    if (options.touch) flags.enable_touch_support = true;
    let environment;
    Object.defineProperty(window, 'environment', {
        configurable: true,
        get: () => environment,
        set: (value) => {
            if (value) value.flags = Object.assign(value.flags || {}, flags);
            environment = value;
        }
    });

    // The player probes for TV-style limits; without this, video stays at 720p30.
    if (window.MediaSource) {
        const limits = { width: 7680, height: 4320, framerate: 120, bitrate: 200000000, channels: 8 };
        const supported = MediaSource.isTypeSupported.bind(MediaSource);
        MediaSource.isTypeSupported = (type) => {
            const [mime, ...params] = String(type).split(';').map((p) => p.trim());
            const kept = [mime];
            for (const param of params) {
                const [key, ...rest] = param.split('=');
                const name = key.trim().toLowerCase();
                const value = rest.join('=').replace(/"/g, '').trim();
                if (name in limits) {
                    if (!(Number(value) > 0 && Number(value) <= limits[name])) return false;
                } else if (name === 'eotf') {
                    if (value !== 'bt709') return false;
                } else {
                    kept.push(param);
                }
            }
            return supported(kept.join('; '));
        };
    }

    // Key codes the TV interface understands.
    const KEYS = { back: 32769, select: 32768, up: 32780, down: 32781, left: 32782, right: 32783 };
    const send = (type, keyCode) => {
        const event = new Event(type);
        event.keyCode = keyCode;
        document.dispatchEvent(event);
    };
    const press = (keyCode) => { send('keydown', keyCode); send('keyup', keyCode); };

    let throttled = false;
    window.addEventListener('wheel', (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (throttled || !(e.deltaX || e.deltaY)) return;
        press(e.deltaY ? (e.deltaY < 0 ? KEYS.up : KEYS.down) : (e.deltaX < 0 ? KEYS.left : KEYS.right));
        throttled = true;
        setTimeout(() => { throttled = false; }, 100);
    }, { passive: false, capture: true });

    window.addEventListener('mousedown', (e) => { if (e.button === 2) press(KEYS.back); }, true);

    if (!options.touch) return;
    window.addEventListener('DOMContentLoaded', () => {
        const bar = document.createElement('div');
        bar.id = 'viewdeck-touch';
        bar.style.cssText = 'position:fixed;right:2vw;bottom:3vh;z-index:99999;display:flex;gap:1vw';
        for (const [label, key] of [['\u2190', 'left'], ['\u2191', 'up'], ['\u2193', 'down'],
                                    ['\u2192', 'right'], ['OK', 'select'], ['Back', 'back']]) {
            const button = document.createElement('div');
            button.textContent = label;
            button.style.cssText = 'width:64px;height:64px;border-radius:50%;background:#272727;color:#fff;'
                + 'opacity:.85;display:flex;align-items:center;justify-content:center;'
                + 'font:bold 18px sans-serif;user-select:none;touch-action:none';
            button.addEventListener('pointerdown', () => send('keydown', KEYS[key]));
            button.addEventListener('pointerup', () => send('keyup', KEYS[key]));
            button.addEventListener('pointercancel', () => send('keyup', KEYS[key]));
            bar.appendChild(button);
        }
        // Keep the TV interface from also treating these touches as a press.
        for (const type of ['pointerdown', 'pointerup', 'mousedown', 'mouseup', 'click']) {
            bar.addEventListener(type, (e) => e.stopPropagation());
        }
        document.body.appendChild(bar);
    });
})();
