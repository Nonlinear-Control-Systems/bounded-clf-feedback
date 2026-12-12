"""Exercise the local interactive pages with Chromium and no network access."""
import argparse
import base64
from pathlib import Path
import re
import tempfile

import numpy as np
from playwright.sync_api import sync_playwright

from build_demo import PAGES, pack
from dynamics import HERE, corners, load
from examples import Scalar


def check_data(root, name, cache):
    text = (root / PAGES[name][0]).read_text(encoding="utf-8")
    assert '<html lang="en">' in text and "@@" not in text
    raw = re.search(r'const encoded="([A-Za-z0-9+/=]+)"', text)[1]
    embedded = np.frombuffer(base64.b64decode(raw), dtype="<f8")
    expected, _ = pack(name, load(name, cache))
    np.testing.assert_array_equal(embedded, expected.ravel())


def check_sizes(page):
    for width in (320, 390, 740, 768, 1024, 1280):
        page.set_viewport_size({"width":width, "height":850})
        sizes = page.evaluate("""() => [document.documentElement.scrollWidth,
            ...Array.from(document.querySelectorAll(".values b, nav button"),
                          e=>e.scrollWidth-e.clientWidth)]""")
        assert sizes[0] == width and max(sizes[1:], default=0) <= 1, (page.url, width, sizes)


def check_controls(page, name):
    page.set_default_timeout(4000)
    check_sizes(page)
    combos = page.evaluate("""() => {
        let count=0;
        for(let a=0;a<scene.starts.length;a++) {
            $("start").selectedIndex=a;
            $("start").dispatchEvent(new Event("change"));
            for(let l=0;l<scene.tabs.length;l++) {
                buttons[l].click();
                if(start!==a || law!==l)throw Error("Incorrect selection");
                for(const i of [0,145,Math.floor(maxIndex/2),maxIndex]) {
                    jump(i);
                    if(index!==i || +$("seek").value!==i)throw Error("Wrong sample");
                    const content=["instrument","lyap","input","values","status"]
                        .map(id=>$(id).outerHTML).join("");
                    if(/NaN|Infinity|undefined/.test(content))throw Error("Nonfinite display");
                }
                count++;
            }
        }
        return count;
    }""")
    for selector in ("#scale", "#view", "#range"):
        loc = page.locator(selector)
        if loc.is_visible():
            for i in [1,0]:
                loc.select_option(index=i)
    page.select_option("#start", index=0)
    page.locator("nav button").first.click()
    page.click("#reset")
    page.select_option("#speed", "4")
    page.click("#play")
    page.wait_for_function("index > 0")
    page.click("#play")
    assert page.evaluate("!running && index > 0")
    page.locator("#seek").press("End")
    assert page.evaluate("index === maxIndex")
    page.locator("#seek").press("Home")
    assert page.evaluate("index === 0")
    page.locator("#input").click(position={"x":170, "y":70})
    assert page.evaluate("index > 0")
    page.click("#reset")
    if name == "pendulum":
        page.select_option("#start", index=4)
        page.click("#peak")
        assert page.evaluate('law===2 && index===145 && $("level").textContent==="Outside K"')
        page.locator("nav button").first.click()
        assert page.evaluate('law===0 && index===145 && $("level").textContent==="Inside K"')
    if name == "hpa":
        for start, j in enumerate((126,291,251)):
            page.select_option("#start", index=start)
            page.click("#peak")
            assert page.evaluate("""j=>law===3 && index===j && get(3,4,j-1)<=.015 && get(3,4,j)>.015""",j)
    if name == "circle":
        page.click("#peak")
        assert page.evaluate("Math.abs(instant(index)-2*Math.PI) <= .0075")
        assert page.evaluate("Array.from({length:maxIndex+1},(_,i)=>get(0,2,i)).every(u=>u===0)")
    if name == "scalar":
        page.click("#peak")
        assert page.evaluate('law===3 && $("view").selectedIndex===1')
        x = np.linspace(-.5,2,251)
        for l, (k,m) in enumerate(((.5,2),(1,2),(4,2),(1,1))):
            actual = page.evaluate("([xs,l])=>xs.map(x=>response(l,x))", [x.tolist(),l])
            np.testing.assert_allclose(actual, Scalar.u(x,k,m), atol=2e-15)
        assert page.evaluate("response(3,0,true)===1 && response(2,0,true)===0")
    if name == "corners":
        page.click("#peak")
        assert page.evaluate("index===maxIndex && Math.abs(tValue(index))===.02")
        page.locator("#probe").press("End")
        assert page.evaluate('law===1 && $("probe").value==="80"')
        for sign in (-1,1):
            z = np.linspace(-.8,.8,81)
            t = sign * np.geomspace(.46, .02, 11)
            actual = page.evaluate("([ts,zs])=>ts.map(t=>zs.map(z=>scaled(t,z)))",
                                   [t.tolist(),z.tolist()])
            tt = t[:,None]
            expected = (corners(tt,tt**2*(1+z))-corners(tt,tt**2))/tt**3
            np.testing.assert_allclose(actual,expected,atol=1e-12,rtol=1e-12)
            h = 1e-6*t*t
            below = (corners(t,t*t)-corners(t,t*t-h))/h
            above = (corners(t,t*t+h)-corners(t,t*t))/h
            np.testing.assert_allclose(page.evaluate("ts=>ts.map(lowerSlope)", t.tolist()),below,atol=2e-6)
            np.testing.assert_allclose(above,0,atol=1e-8)
    page.click("summary")
    check_sizes(page)
    print(name, combos, "view combinations OK", flush=True)


def run(root, cache):
    errors = []
    with sync_playwright() as play:
        browser = play.chromium.launch()
        page = browser.new_page(offline=True)
        page.on("pageerror", lambda e: errors.append(str(e)[:200]))
        page.on("request", lambda r: errors.append(r.url) if not r.url.startswith("file:") else None)
        page.on("console", lambda m: errors.append(m.text[:200]) if m.type=="error" else None)
        index = (root / "index.html").resolve().as_uri()
        page.goto(index)
        check_sizes(page)
        for name, (filename, *_) in PAGES.items():
            check_data(root,name,cache)
            page.click('a[href="'+filename+'"]')
            page.wait_for_url((root / filename).resolve().as_uri())
            check_controls(page,name)
            assert not errors, errors[:3]
            page.click('a[href="index.html"]')
            page.wait_for_url(index)
        browser.close()
    assert not errors, errors[:3]
    print("Offline navigation, layouts, controls and numerical data OK")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dir", type=Path, default=HERE.parent / "docs")
    cli.add_argument("--cache", type=Path)
    args = cli.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        run(args.dir, args.cache or Path(tmp))
