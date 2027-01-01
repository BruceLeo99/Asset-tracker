"""Optional smoke test with installed Chrome or Chromium and an isolated demo."""
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path

from server import Handler, ThreadingHTTPServer, Store


class BrowserFixture(Handler):
    """Run the workflow only in the temporary test server."""

    def reply(self, body, status=200, mime="application/json"):
        if self.path == "/app.js":
            body += b"""
async function exercise(){
    while(!state) await new Promise(resolve=>setTimeout(resolve,20));
    const submit=()=>form.onsubmit({preventDefault(){}});
    for(const lang of [...languageCodes.slice(1),'en']){
      languagePicker.value=lang;
      languagePicker.onchange();
      if(document.documentElement.lang!==lang||$('h1').textContent!==tr('Dashboard')) throw Error('Language '+lang);
      if(!$('.list').textContent.includes('Savings')) throw Error('Account translated');
      $('#quick').click();
      if($('#addMore').textContent!==tr('Add more transactions')||form.elements.kind.value!=='expense') throw Error('Translated form');
      const expected=tr(amountError);
      if(!expected||(lang!=='en'&&expected===amountError)) throw Error('Missing amount translation '+lang);
      const field=form.elements.value;
      form.elements.description.value='Validation';
      form.elements.category.selectedIndex=1;
      if(field.checkValidity()||field.validationMessage!==expected) throw Error('Empty amount '+lang);
      field.value='1,2.3';
      field.dispatchEvent(new Event('input',{bubbles:true}));
      if(!field.checkValidity()) throw Error('Stale validation '+lang);
      await submit();
      if(!dialog.open||$('form p').textContent!==expected) throw Error('Malformed amount '+lang);
      if(lang==='de'){
        field.value='10,75';
        $('#addMore').click();
        const next=document.querySelectorAll('.entryBox')[1].elements;
        next.description.value='Invalid second row';
        next.category.selectedIndex=1;
        next.value.value='1.2,3';
        await submit();
        const message=$('form p').textContent;
        if(!message.startsWith('#2 ')||!message.endsWith(expected)) throw Error('Translated batch error');
      }
      $('#cancel').click();
    }
    $('#theme').click();
    currency.value='USD';
    await load();
    $('#quick').click();
    form.elements.namedItem('name').value='Test cash';
    form.elements.opening.value='10,00';
    await submit();
    $('#quick').click();
    form.elements.description.value='Bus';
    form.elements.category.selectedIndex=1;
    form.elements.value.value='2,55';
    await submit();
    if($('.total').textContent!=='$7.45') throw Error('Wrong balance');
    $('#rows [data-id]').click();
    await submit();
    if($('.total').textContent!=='$10.00') throw Error('Removal failed');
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
    $('[data-page="Accounts"]').click();
    if(!$('.list [data-delete]').disabled) throw Error('Non-zero deletion allowed');
    $('[data-page="Dashboard"]').click();
    $('#newCurrency').click();
    f.code.value='JPY';
    f.decimals.value='0';
    await submit();
    $('#quick').click();
    f.namedItem('name').value='Travel';
    await submit();
    if(state.entries[0].kind!=='opening'||state.entries[0].minor!=='0'||!$('#rows i.opening')) throw Error('Missing opening');
    $('[data-page="Accounts"]').click();
    $('.list button').click();
    await submit();
    if(state.accounts.length) throw Error('Delete account');
    $('.deleted button').click();
    await submit();
    $('[data-page="Dashboard"]').click();
    currency.value='EUR';
    await load();
    $('#quick').click();
    choose('transfer');
    f.value.value='25';
    await submit();
    if(state.entries[0].kind!=='transfer'||state.total!=='1434380') throw Error('Transfer');
    const transfers=$('[data-group="transfers"]');
    if(!transfers.textContent.includes('25.00')||!transfers.textContent.includes('Savings')) throw Error('Transfer breakdown');
    if(transfers.querySelector('strong')) throw Error('Unexpected transfer total');
    $('.summary').click();
    if(!$('#movementCards').textContent.includes('Net received')) throw Error('Summary');
    $('.summary').click();
    const originalRows=state.movements.transfers.rows;
    state.movements.transfers.rows=Array(8).fill(originalRows[0]);
    renderMovements();
    const breakdown=$('[data-group="transfers"] ul');
    breakdown.scrollTop=50;
    if(breakdown.scrollTop===0||breakdown.clientHeight>=breakdown.scrollHeight) throw Error('Scrolling breakdown');
    state.movements.transfers.rows=originalRows;
    renderMovements();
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
    if(!$('[data-group="outgoing"] li').textContent.includes('JPY 15,000')) throw Error('Outgoing breakdown');
    const waitForLoad=async()=>{
      while(!$('#loading').hidden) await new Promise(resolve=>setTimeout(resolve,20));
      if(!$('#error').hidden) throw Error($('#error span').textContent);
    };
    const toggleCurrency=async code=>{
      $('#currencyMenu').open=true;
      $('#currencyChoices input[value="'+code+'"]').click();
      await waitForLoad();
    };
    await toggleCurrency('JPY');
    await toggleCurrency('USD');
    currency.value='USD';
    await currency.onchange();
    if(state.code!=='USD'||state.others.length!==2||!$('#quick').textContent.includes('USD')) throw Error('Active currency');
    $('#quick').click();
    if(f.account.selectedOptions[0].textContent!=='Test cash') throw Error('Active currency entry');
    $('#cancel').click();
    currency.value='EUR';
    await currency.onchange();
    if(views().length!==3||document.querySelectorAll('.trend').length!==3||
       $('.trend[data-code=JPY] .total').textContent!=='JPY 15,000'||
       $('.trend[data-code=USD] .total').textContent!=='$13.00') throw Error('Multiple balances');
    const sent=$('[data-code=EUR][data-group=outgoing]');
    const received=$('[data-code=JPY][data-group=incoming]');
    for(const card of [sent,received]){
      if(card.querySelector('strong')||!card.querySelector('li small').textContent.includes(state.end)) throw Error('Exchange list');
      card.querySelector('.summary').click();
      if(!card.querySelector('li b').textContent.includes('JPY 15,000')) throw Error('Exchange summary');
    }
    received.querySelector('button').click();
    if(sent.querySelector('button').getAttribute('aria-pressed')!=='true'||!received.querySelector('li small')) throw Error('Independent summaries');
    for(const name of ['Accounts','Income','Expenses','Categories','Analytics','Reports','Settings','Backups','Transactions']){
      $('[data-page="'+name+'"]').click();
      if(document.querySelectorAll('#currencyStatus article').length!==3||!$('#currencyStatus').textContent.includes('$13.00')) throw Error('Currency status '+name);
      if(name==='Accounts'){
        $('.accounts[data-code=JPY] .create').click();
        if(!$('#fields').textContent.includes('JPY')) throw Error('Secondary new account');
        $('#cancel').click();
      }
      if(name==='Expenses'){
        $('#extra [data-code=USD] [data-plan-action=new]').click();
        if(f.account.selectedOptions[0].textContent!=='Test cash') throw Error('Secondary schedule');
        $('#cancel').click();
      }
      if(name==='Reports'){
        if(document.querySelectorAll('.report').length!==3||!$('[data-code=JPY] .report').textContent.includes('JPY 15,000')) throw Error('Currency reports');
        const click=HTMLAnchorElement.prototype.click;
        let name;
        HTMLAnchorElement.prototype.click=function(){name=this.download};
        $('#extra [data-code=JPY] .export').click();
        HTMLAnchorElement.prototype.click=click;
        if(!name.includes('-JPY-')) throw Error('Secondary CSV');
      }
    }
    $('#typeFilter input[value=exchange]').click();
    $('#rows .pick').click();
    if(document.querySelectorAll('#rows .pick:checked').length!==2) throw Error('Exchange selection');
    $('#bulk').click();
    if($('dialog h2').textContent!=='Edit transaction') throw Error('Duplicate bulk edit');
    $('#cancel').click();
    $('#rows [data-code=JPY] [data-edit]').click();
    f.received.value='16000';
    await submit();
    if(state.others[0].total!=='16000'||state.total!=='1424380') throw Error('Incoming edit');
    $('[data-page="Dashboard"]').click();
    await toggleCurrency('USD');
    await toggleCurrency('EUR');
    if(state.code!=='JPY'||state.others.length) throw Error('Deselect primary');
    await toggleCurrency('EUR');
    $('#currencyChoices [data-only=JPY]').click();
    await waitForLoad();
    if(state.code!=='JPY'||state.others.length||$('#currencyMenu').open) throw Error('Single currency shortcut');
    if(!$('[data-group="incoming"] li').textContent.includes('JPY 16,000')) throw Error('Incoming breakdown');
    $('[data-page="Backups"]').click();
    $('[data-restore]').click();
    await submit();
    $('[data-page="Analytics"]').click();
    if(!$('#extra progress')) throw Error('Analytics');
    $('[data-page="Dashboard"]').click();
    currency.value='EUR';
    await load();
    $('[data-page="Transactions"]').click();
    const chooseFilter=(menu,key)=>$('#'+menu+'Filter input[value="'+key+'"]').click();
    const categoryId=name=>state.categories.find(c=>c.title===name).id;
    $('#typeFilter summary').click();
    chooseFilter('type','expense');
    chooseFilter('type','income');
    if(!$('#typeFilter').open||document.querySelectorAll('#rows tbody tr').length!==15) throw Error('Multiple types');
    $('#accountFilter summary').click();
    if($('#typeFilter').open) throw Error('Filter dismissal');
    chooseFilter('account','1');
    chooseFilter('account','3');
    if($('#rows').textContent.includes('Savings interest')) throw Error('Multiple accounts');
    $('#categoryFilter summary').click();
    chooseFilter('category',categoryId('Coffee'));
    chooseFilter('category',categoryId('Salary'));
    if(document.querySelectorAll('#rows tbody tr').length!==2||!$('#rows').textContent.includes('Corner Cafe')||
      !$('#rows').textContent.includes('Monthly salary')) throw Error('Multiple categories');
    $('#order').value='Oldest';
    $('#order').onchange();
    if(!$('#rows tbody tr').textContent.includes('Monthly salary')) throw Error('Filtered order');
    for(const menu of ['category','account','type']) $('#'+menu+'Filter button').click();
    if(document.querySelectorAll('#rows tbody tr').length!==state.entries.length) throw Error('Clear selections');
    $('#order').value='Newest';
    $('#filters input').value='corner';
    $('#filters input').dispatchEvent(new Event('input',{bubbles:true}));
    if(document.querySelectorAll('.pick').length!==1) throw Error('Search');
    $('#rows [data-copy]').click();
    const beforeBatch=state.entries.length;
    f.value.value='1';
    $('#addMore').click();
    const second=document.querySelectorAll('.entryBox')[1].elements;
    second.category.selectedIndex=1;
    second.description.value='Lunch';
    second.value.value='3,50';
    if(!form.reportValidity()||f.gross) throw Error('Batch fields');
    await submit();
    if(state.entries.length!==beforeBatch+2||state.entries[0].minor!=='-350'||state.entries[1].minor!=='-100') throw Error('Batch');
    $('#undo').click();
    await submit();
    $('[data-page="Dashboard"]').click();
    $('[data-page="Income"]').click();
    $('[data-plan-action="new"]').click();
    f.description.value='Part time';
    f.net.value='50,00';
    f.frequency.value='monthly';
    await submit();
    $('[data-plan-action="settle"]').click();
    await submit();
    if(state.total!=='1439380') throw Error('Plan confirmation');
    $('#undo').click();
    await submit();
    $('[data-page="Expenses"]').click();
    if(!$('#extra progress')) throw Error('Expenses');
    $('[data-page="Dashboard"]').click();
    $('[data-page="Categories"]').click();
    $('[data-category-op="create"]').click();
    f.namedItem('name').value='Royalties';
    await submit();
    if(!state.categories.some(c=>c.title==='Royalties')) throw Error('New category');
    $('[data-page="Transactions"]').click();
    $('.pick').click();
    $('#bulk').click();
    f.field.value='location';
    f.value.value='Test location';
    await submit();
    if(state.entries[0].location!=='Test location') throw Error('Bulk edit');
    $('#undo').click();
    await submit();
    $('[data-page="Settings"]').click();
    $('[data-widget="income"]').click();
    $('[data-page="Dashboard"]').click();
    if(!$('#metrics article').hidden) throw Error('Widget preference');
    $('[data-page="Settings"]').click();
    $('#resetWidgets').click();
    period.value='custom';
    $('#fromDate').value=$('#toDate').value;
    await load();
    $('[data-page="Reports"]').click();
    if(!$('.export')||document.querySelectorAll('.report tbody tr').length!==1) throw Error('Report range');
    let exported;
    const original=HTMLAnchorElement.prototype.click;
    HTMLAnchorElement.prototype.click=function(){exported=this.href};
    $('.export').click();
    HTMLAnchorElement.prototype.click=original;
    if(!exported?.startsWith('blob:')) throw Error('CSV export');
    currency.value='USD';
    await load();
    $('[data-page="Dashboard"]').click();
    $('#quick').click();
    choose('adjustment');
    f.value.value='-13';
    await submit();
    $('[data-page="Accounts"]').click();
    $('.list [data-delete]').click();
    await submit();
    $('.deleted [data-history]').click();
    while(page!=='Transactions'||$('#content').hidden) await new Promise(resolve=>setTimeout(resolve,20));
    if(!$('#accountFilter input:checked')||!$('#rows').textContent.includes('Test cash (deleted)')) throw Error('Deleted history');
    currency.value='EUR';
    period.value='30';
    await load();
    $('[data-page="Dashboard"]').click();
    document.title='Workflow passed';
}
exercise().catch(error=>document.title=error.message);
"""
        super().reply(body, status, mime)


def check():
    chrome = next((p for p in (shutil.which("google-chrome"), shutil.which("chromium"),
                               shutil.which("chromium-browser"),
                               "C:/Program Files/Google/Chrome/Application/chrome.exe")
                   if p and Path(p).is_file()), None)
    if not chrome:
        raise SystemExit("Optional browser check requires an installed Chrome or Chromium.")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        root = Path(folder)
        with ThreadingHTTPServer(("127.0.0.1", 0), BrowserFixture) as server:
            server.store = Store(root / "demo.sqlite", True)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                result = subprocess.run([
                    chrome, "--headless=new", "--disable-gpu", "--no-first-run",
                    "--disable-background-networking", f"--user-data-dir={root / 'profile'}",
                    "--virtual-time-budget=20000", "--dump-dom",
                    f"http://127.0.0.1:{server.server_port}/"
                ], capture_output=True, timeout=30, check=True)
                html = result.stdout.decode("utf8", errors="replace")
                if not all(s in html for s in ("Workflow passed", "14,343.80", "Corner Cafe")):
                    raise RuntimeError((html[:300], html[-500:], result.stderr[:300]))
                print("Chrome workflow passed.")
            finally:
                server.shutdown()


if __name__ == "__main__":
    check()


