"""Optional Windows smoke test with installed Chrome and an isolated demo."""
import subprocess
import tempfile
import threading
from pathlib import Path

from server import Handler, ThreadingHTTPServer, Store


class BrowserFixture(Handler):
    """Run the workflow only in the temporary test server."""

    def reply(self, body, status=200, mime="application/json"):
        if mime == "text/javascript":
            body += b"""
async function exercise(){
    while(!state) await new Promise(resolve=>setTimeout(resolve,20));
    $('#theme').click();
    currency.value='USD';
    await load();
    $('#quick').click();
    form.elements.namedItem('name').value='Test cash';
    form.elements.opening.value='10';
    const submit=()=>form.onsubmit({preventDefault(){}});
    await submit();
    $('#quick').click();
    form.elements.description.value='Bus';
    form.elements.category.selectedIndex=1;
    form.elements.value.value='2.55';
    await submit();
    if($('#total').textContent!=='$7.45') throw Error('Wrong balance');
    $('#rows [data-id]').click();
    await submit();
    if($('#total').textContent!=='$10.00') throw Error('Removal failed');
    const f=form.elements;
    const choose=kind=>{ f.kind.value=kind; f.kind.onchange(); };
    $('#quick').click();
    choose('adjustment');
    f.value.value='2';
    await submit();
    if(state.entries[0].description!=='Balance Adjustment') throw Error('Default description');
    $('#rows [data-edit]').click();
    f.value.value='3';
    await submit();
    if(state.total!=='1300') throw Error('Edit failed');
    $('#newCurrency').click();
    f.code.value='JPY';
    f.decimals.value='0';
    await submit();
    $('#quick').click();
    f.namedItem('name').value='Travel';
    await submit();
    $('[data-page="Accounts"]').click();
    $('#list button').click();
    await submit();
    if(state.accounts.length) throw Error('Delete account');
    $('#deleted button').click();
    await submit();
    $('[data-page="Dashboard"]').click();
    currency.value='EUR';
    await load();
    $('#quick').click();
    choose('transfer');
    f.value.value='25';
    await submit();
    if(state.entries[0].kind!=='transfer'||state.total!=='1434380') throw Error('Transfer');
    $('[data-page="Backups"]').click();
    $('#backup').click();
    await submit();
    $('[data-page="Dashboard"]').click();
    $('#quick').click();
    choose('exchange');
    f.target.value=state.directory.find(a=>a.currency==='JPY').id;
    f.value.value='100';
    f.received.value='15000';
    await submit();
    if(state.total!=='1424380') throw Error('Exchange');
    currency.value='JPY';
    await load();
    $('#rows [data-edit]').click();
    f.received.value='16000';
    await submit();
    if(state.total!=='16000') throw Error('Incoming edit');
    $('[data-page="Backups"]').click();
    $('[data-restore]').click();
    await submit();
    $('[data-page="Analytics"]').click();
    if(!$('#extra progress')) throw Error('Analytics');
    $('[data-page="Dashboard"]').click();
    currency.value='EUR';
    await load();
    document.title='Workflow passed';
}
exercise().catch(error=>document.title=error.message);
"""
        super().reply(body, status, mime)


def check():
    chrome = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        root = Path(folder)
        with ThreadingHTTPServer(("127.0.0.1", 0), BrowserFixture) as server:
            server.store = Store(root / "demo.sqlite", True)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                result = subprocess.run([
                    chrome, "--headless=new", "--disable-gpu", "--no-first-run",
                    "--disable-background-networking", f"--user-data-dir={root / 'profile'}",
                    "--virtual-time-budget=8000", "--dump-dom",
                    f"http://127.0.0.1:{server.server_port}/"
                ], capture_output=True, timeout=30, check=True)
                html = result.stdout.decode("utf8", errors="replace")
                if not all(s in html for s in ("Workflow passed", "14,343.80", "Corner Cafe")):
                    raise RuntimeError((html[:300], html[-500:], result.stderr[:300]))
                print("Chrome rendered demo balance and recent transactions.")
            finally:
                server.shutdown()


if __name__ == "__main__":
    check()


