// Вики: поиск по всем страницам, меню на телефоне, текущий раздел в
// оглавлении, кнопки «Копировать» у блоков кода.
const {body} = document;
const ru = document.documentElement.lang === 'ru';

// Поиск
const input = document.getElementById('search');
const results = document.getElementById('results');
const EN = '`qwertyuiop[]asdfghjkl;\'zxcvbnm,.';
const RU = 'ёйцукенгшщзхъфывапролджэячсмитьбю';
let index, words;

async function load() {
    index ??= await fetch('search.json').then(r => r.json()).catch(() => []);
    words ??= new Set(index.flatMap(e => `${e.title} ${e.section} ${e.text}`.toLocaleLowerCase().match(/[\p{L}\d]{4,}/gu) ?? []));
    return index;
}

const swapLayout = q => [...q].map(c => RU[EN.indexOf(c)] ?? EN[RU.indexOf(c)] ?? c).join('');

function distance(a, b, limit) {
    if (Math.abs(a.length - b.length) > limit)
        return limit + 1;
    let row = Array.from({length: b.length + 1}, (_, i) => i);
    for (let i = 1; i <= a.length; i++) {
        const next = [i];
        for (let j = 1; j <= b.length; j++)
            next[j] = Math.min(row[j] + 1, next[j - 1] + 1, row[j - 1] + (a[i - 1] !== b[j - 1]));
        row = next;
    }
    return row[b.length];
}

function fixTypos(q) {
    return q.split(/\s+/).map(word => {
        const limit = word.length > 6 ? 2 : 1;
        let best = word, least = limit + 1;
        for (const known of words) {
            const d = distance(word, known, limit);
            if (d < least)
                [best, least] = [known, d];
        }
        return best;
    }).join(' ');
}

function find(q) {
    const parts = q.split(/\s+/).filter(Boolean);
    return index.map(e => {
        const section = e.section.toLocaleLowerCase(), title = e.title.toLocaleLowerCase();
        const all = `${title} ${section} ${e.text.toLocaleLowerCase()}`;
        if (!parts.every(w => all.includes(w)))
            return null;
        return {e, parts, score: parts.reduce((n, w) => n + 3 * section.includes(w) + 2 * title.includes(w), 0)};
    }).filter(Boolean).sort((a, b) => b.score - a.score).slice(0, 10);
}

function marked(text, parts) {
    const node = document.createElement('span');
    const pattern = new RegExp(`(${parts.map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})`, 'gi');
    text.split(pattern).forEach((piece, i) => {
        node.append(i % 2 ? Object.assign(document.createElement('mark'), {textContent: piece}) : piece);
    });
    return node;
}

function row({e, parts}, i) {
    const link = document.createElement('a');
    link.href = e.page + (e.anchor ? `#${e.anchor}` : '');
    link.id = `result-${i}`;
    link.role = 'option';
    const icon = document.querySelector(`.pages a[href="${e.page}"] svg`);
    const found = e.text.toLocaleLowerCase().indexOf(parts[0]);
    const at = found > 30 ? e.text.indexOf(' ', found - 30) + 1 : 0;
    const small = document.createElement('small');
    small.append(e.section === e.title ? '' : `${e.title} · `, at ? '…' : '', marked(`${e.text} `.slice(at, at + 90).replace(/\s\S*$/, ''), parts), '…');
    link.append(icon.cloneNode(true), marked(e.section, parts), small);
    return link;
}

function select(link) {
    for (const a of results.querySelectorAll('a'))
        a.setAttribute('aria-selected', String(a === link));
    link?.scrollIntoView({block: 'nearest'});
    input.setAttribute('aria-activedescendant', link?.id ?? '');
}

function close() {
    results.hidden = true;
    input.setAttribute('aria-expanded', 'false');
}

async function search() {
    const q = input.value.trim().toLocaleLowerCase();
    if (!q)
        return close();
    await load();
    let hits = find(q), note = '';
    for (const other of hits.length ? [] : [swapLayout(q), fixTypos(q), fixTypos(swapLayout(q))]) {
        hits = find(other);
        if (hits.length) {
            note = body.dataset.shown.replace('{}', other);
            break;
        }
    }
    if (!hits.length)
        note = body.dataset.nothing;
    results.replaceChildren(...note ? [Object.assign(document.createElement('p'), {textContent: note})] : [], ...hits.map(row));
    results.hidden = false;
    input.setAttribute('aria-expanded', 'true');
    select(results.querySelector('a'));
}

input.addEventListener('input', search);
input.addEventListener('focus', search);
input.addEventListener('keydown', e => {
    const links = [...results.querySelectorAll('a')];
    const at = links.findIndex(a => a.ariaSelected === 'true');
    if (e.key === 'Enter') {
        links[at]?.click();
        close();
    } else if (e.key === 'Escape') {
        input.value = '';
        close();
    } else if (links.length && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) {
        e.preventDefault();
        select(links[(at + (e.key === 'ArrowDown' ? 1 : -1) + links.length) % links.length]);
    }
});
addEventListener('pointerdown', e => e.target.closest('.search') || close());
results.addEventListener('click', close);
addEventListener('keydown', e => {
    if (e.code === 'Slash' && !e.ctrlKey && !e.metaKey && !e.altKey && document.activeElement !== input) {
        e.preventDefault();
        input.focus();
    }
});

// Меню на телефоне
const menu = document.querySelector('.menu');
const setMenu = open => {
    body.classList.toggle('nav-open', open);
    menu.setAttribute('aria-expanded', String(open));
};
menu.addEventListener('click', () => {
    setMenu(true);
    document.querySelector('.pages a[aria-current]')?.focus();
});
addEventListener('click', e => {
    if (body.classList.contains('nav-open') && !e.target.closest('.menu, .pages'))
        setMenu(false);
});
addEventListener('keydown', e => {
    if (e.key === 'Escape' && body.classList.contains('nav-open')) {
        setMenu(false);
        menu.focus();
    }
});

// Текущий раздел в оглавлении
const links = new Map([...document.querySelectorAll('.contents a')].map(a => [decodeURIComponent(a.hash.slice(1)), a]));
const seen = new IntersectionObserver(entries => {
    for (const {isIntersecting, target} of entries) {
        if (isIntersecting)
            links.forEach((a, id) => a.classList.toggle('active', id === target.id));
    }
}, {rootMargin: '-15% 0px -70% 0px'});
document.querySelectorAll('main :is(h2, h3)[id]').forEach(h => seen.observe(h));

// Копирование кода
for (const pre of document.querySelectorAll('pre.code')) {
    const label = ru ? 'Копировать' : 'Copy';
    const button = Object.assign(document.createElement('button'), {type: 'button', textContent: label});
    button.addEventListener('click', async () => {
        const code = pre.querySelector('code');
        try {
            await navigator.clipboard.writeText(code.textContent.trim());
            button.textContent = ru ? 'Скопировано' : 'Copied';
        } catch {
            getSelection().selectAllChildren(code);
            button.textContent = ru ? 'Выделено' : 'Selected';
        }
        setTimeout(() => (button.textContent = label), 1600);
    });
    pre.append(button);
}
