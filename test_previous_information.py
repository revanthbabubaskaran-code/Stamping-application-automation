"""Local regression fixture; no requests to the Labour portal."""
import queue
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / '.build-deps'))
from playwright.sync_api import sync_playwright
from stamping_assistant import PortalWorker


def test_repeated_identifiers(certificate=None):
    if certificate:
        from stamping_assistant import extract_certificate_document
        _, _, _, machines = extract_certificate_document(certificate)
    else:
        machines = [{'Application number': str(1907563 + i),
                     'Previous CV number': f'SLM/547/{44633+i:06d}'} for i in range(3)]
    rows = []
    for i in range(len(machines)):
        rows.append(f'''<div class="record">
        <label>Online/Other State<select><option value="online">Online</option></select></label>
        <label for="date{i}">Certificate Date</label><input id="date{i}" readonly>
        <label for="app{i}">Application Number</label><input id="app{i}">
        <label for="cv{i}">Certificate Number</label><input id="cv{i}">
        <button>{'Add' if i == 0 else 'Delete'}</button></div>''')
    html = '<section><h3>Previous Information</h3>' + ''.join(rows) + '''</section>
    <script>document.addEventListener('change', e => {
      const row = e.target.closest('.record');
      if (!row) return;
      const inputs = row.querySelectorAll('input');
      if(inputs[1].value && inputs[2].value) inputs[0].value='30-12-2025';
    });</script>'''
    with sync_playwright() as pw:
        chrome = next((ROOT / '.pw-browsers').glob('chromium-*/chrome-win64/chrome.exe'))
        browser = pw.chromium.launch(executable_path=str(chrome), headless=True)
        page = browser.new_page()
        page.set_content(html)
        worker = PortalWorker(queue.Queue())
        worker.page = page
        for attempt in range(2):
            skipped, filled = [], []
            worker._fill_items_and_previous_information([], machines, skipped, filled)
            assert not skipped, skipped
            for i, machine in enumerate(machines):
                assert page.locator(f'#app{i}').input_value() == machine['Application number']
                assert page.locator(f'#cv{i}').input_value() == machine['Previous CV number']
                assert page.locator(f'#date{i}').input_value() == '30-12-2025'
            assert page.locator('.record').count() == len(machines)
        browser.close()
    print(f'PASS: {len(machines)} certificate/application pairs, dates, and repeat attempt')


def test_online_only_model_fallback():
    """A stale Model Name row may rerender with only Online/Other State."""
    from stamping_assistant import PortalWorker
    html = '''
    <section>
      <h3>Previous Information</h3>
      <div class="record">
        <label>Online/Other State<select id="state0"><option value="">Select</option><option value="online">Online</option><option value="other">Other State</option></select></label>
        <label>Certificate Date<input id="date0" readonly></label>
        <label>Application Number<input id="app0"></label>
        <label>Certificate Number<input id="cv0"></label>
        <button id="add">Add</button>
      </div>
    </section>
    <script>
      document.querySelector('#add').addEventListener('click', () => {
        const row = document.createElement('div'); row.className = 'record';
        row.innerHTML = `<label>Model Name<select id="state1"><option value="">Select</option><option value="loading">Loading</option></select></label>
          <label>Certificate Date<input id="date1" readonly></label>
          <label>Application Number<input id="app1"></label>
          <label>Certificate Number<input id="cv1"></label>
          <button>Delete</button>`;
        document.querySelector('section').append(row);
        setTimeout(() => {
          const select = document.querySelector('#state1');
          select.innerHTML = '<option value="">Select</option><option value="online">Online</option><option value="other">Other State</option>';
        }, 100);
      });
      document.addEventListener('change', e => {
        if (e.target.id === 'state1' && e.target.value === 'online') {
          const label = e.target.closest('label'); label.firstChild.textContent = 'Online/Other State';
        }
        const row = e.target.closest('.record'); if (!row) return;
        const app = row.querySelector('[id^="app"]'), cv = row.querySelector('[id^="cv"]');
        if (app.value && cv.value) row.querySelector('[id^="date"]').value = '30-12-2025';
      });
    </script>'''
    machines = [
        {'Application number': '1899952', 'Previous CV number': 'SLM/74/043335', 'Instrument description': 'Non-Automatic Weighing Instruments - Electronic Class III and IIII'},
        {'Application number': '1899952', 'Previous CV number': 'SLM/74/043334', 'Instrument description': 'Non-Automatic Weighing instruments both mechanical and electronics Class I and II'},
    ]
    with sync_playwright() as pw:
        chrome = next((ROOT / '.pw-browsers').glob('chromium-*/chrome-win64/chrome.exe'))
        browser = pw.chromium.launch(executable_path=str(chrome), headless=True)
        page = browser.new_page()
        page.set_content(html)
        worker = PortalWorker(queue.Queue())
        worker.page = page
        skipped, filled = [], []
        worker._fill_items_and_previous_information([], machines, skipped, filled)
        assert not skipped, skipped
        assert page.locator('#state1').input_value() == 'online'
        for i, machine in enumerate(machines):
            assert page.locator(f'#app{i}').input_value() == machine['Application number']
            assert page.locator(f'#cv{i}').input_value() == machine['Previous CV number']
            assert page.locator(f'#date{i}').input_value() == '30-12-2025'
        browser.close()
    print('PASS: Online-only fallback selected Online and filled both identifiers/date')


def test_machine_quantity_columns_with_rowspans():
    """Continuation machine rows must keep the correct per-spec quantity header."""
    from stamping_assistant import PortalWorker

    html = '''
    <h3>Items to be verified</h3>
    <table>
      <thead><tr>
        <th>Items</th><th>Total Quantity</th><th>Quantity (As Per Specification)</th>
        <th>Denomination</th><th>Class</th><th>Max</th><th>Min</th><th>e/d</th>
        <th>Make</th><th>Model</th><th>Machine No.</th><th>Previous CV No.</th>
      </tr></thead>
      <tbody>
        <tr>
          <td rowspan="2">Non-Automatic Weighing Instruments – Electronic Class III and IIII</td>
          <td rowspan="2"><input value="2" readonly></td>
          <td><input id="spec1"></td>
          <td><select><option value="">Select</option><option value="200kg">200 kg.</option></select></td>
          <td><select><option value="">Select</option><option value="III">III</option></select></td>
          <td><input></td><td><input></td><td><input></td><td><input></td><td><input></td><td><input></td>
          <td><select><option value="">Select</option><option value="CV-1">CV-1</option><option value="CV-2">CV-2</option></select></td>
        </tr>
        <tr>
          <td><input id="spec2"></td>
          <td><select><option value="">Select</option><option value="30kg">30 kg.</option></select></td>
          <td><select><option value="">Select</option><option value="III">III</option></select></td>
          <td><input></td><td><input></td><td><input></td><td><input></td><td><input></td><td><input></td>
          <td><select><option value="">Select</option><option value="CV-1">CV-1</option><option value="CV-2">CV-2</option></select></td>
        </tr>
      </tbody>
    </table>'''
    machines = [
        {'Instrument description': 'Non-Automatic Weighing Instruments - Electronic Class III and IIII',
         'Quantity': '1', 'Denomination': '200 kg.', 'Class': 'III', 'Maximum capacity': '100/200kg',
         'Minimum capacity': '200g', 'Verification interval (e/d)': '10/20g', 'Instrument make': 'Opal',
         'Instrument model': 'WEP', 'Machine number': '1501085', 'Previous CV number': 'CV-1'},
        {'Instrument description': 'Non-Automatic Weighing Instruments - Electronic Class III and IIII',
         'Quantity': '1', 'Denomination': '30 kg.', 'Class': 'III', 'Maximum capacity': '15/30kg',
         'Minimum capacity': '40g', 'Verification interval (e/d)': '2/5g', 'Instrument make': 'Opal',
         'Instrument model': 'WEP', 'Machine number': '1501026', 'Previous CV number': 'CV-2'},
    ]
    groups = [{'description': machines[0]['Instrument description'], 'machines': machines}]
    with sync_playwright() as pw:
        chrome = next((ROOT / '.pw-browsers').glob('chromium-*/chrome-win64/chrome.exe'))
        browser = pw.chromium.launch(executable_path=str(chrome), headless=True)
        page = browser.new_page()
        page.set_content(html)
        worker = PortalWorker(queue.Queue())
        worker.page = page
        skipped, filled = [], []
        worker._fill_machine_detail_tables(groups, machines, skipped, filled)
        assert page.locator('#spec1').input_value() == '1'
        assert page.locator('#spec2').input_value() == '1'
        assert 'Machine 1 Quantity (As Per Specification)' in filled
        assert 'Machine 2 Quantity (As Per Specification)' in filled
        browser.close()
    print('PASS: machine quantities map correctly through rowspan continuation rows')


def test_final_review_reads_input_values_and_formatted_cvs():
    """Final review rows may store values in readonly controls, not cell text."""
    html = '''
    <h3>Items to be verified</h3>
    <table><thead><tr><th>Machine No.</th><th>Previous CV No.</th><th>Denomination</th></tr></thead>
      <tbody>
        <tr><td><input readonly value="20241626"></td><td><input readonly value="NMK/83/040621"></td><td>100 kg.</td></tr>
        <tr><td>20241627</td><td><select><option selected>NMK/83/040622</option></select></td><td><input readonly value="200 kg."></td></tr>
      </tbody>
    </table>'''
    machines = [
        {'Machine number': '20241626', 'Previous CV number': 'NMK/83/040621',
         'Weights': '100 kg.'},
        {'Machine number': '20241627', 'Previous CV number': 'NMK/83/040622',
         'Weights': '200 kg.'},
    ]
    with sync_playwright() as pw:
        chrome = next((ROOT / '.pw-browsers').glob('chromium-*/chrome-win64/chrome.exe'))
        browser = pw.chromium.launch(executable_path=str(chrome), headless=True)
        page = browser.new_page()
        page.set_content(html)
        worker = PortalWorker(queue.Queue())
        worker.page = page
        missing = []
        worker._verify_final_review_cvs(machines, missing)
        assert not missing, missing
        browser.close()
    print('PASS: final review confirms formatted CVs and values inside readonly controls')


if __name__ == '__main__':
    test_repeated_identifiers(sys.argv[1] if len(sys.argv) > 1 else None)
    test_online_only_model_fallback()
    test_machine_quantity_columns_with_rowspans()
    test_final_review_reads_input_values_and_formatted_cvs()

