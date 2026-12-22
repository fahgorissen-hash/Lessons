/* Private names + seating plans for the HTML lessons (17 Dec 2026).
   Paste this into the sheet "Name picker - student names (PRIVATE)": Extensions > Apps Script (replace what is there).
   1. Put the staff password between the quotes below (the house cup password works best: then no extra typing).
   2. Deploy > New deployment > gear icon: Web app > Execute as: Me > Who has access: Anyone > Deploy > Authorize access.
   3. Copy the Web app URL (ends in /exec) and send it to Claude.
   The lesson pages can only get ONE class's first names or seating plan at a time, and only with this password. */
const PASSWORD = 'PUT-THE-STAFF-PASSWORD-HERE';
const PLAN_FOLDER = '12KrLTBbREArtR2mZ7KvpU7RlHTK0Qzj5';   // Drive folder "Seating plans (PRIVATE)"

function names_(cls) {
  const v = SpreadsheetApp.getActive().getSheetByName('Names').getDataRange().getDisplayValues();
  const c = v[0].map(h => String(h).trim()).indexOf(String(cls || '').trim());
  if (c < 0) return [];
  return v.slice(1).map(r => String(r[c]).trim()).filter(Boolean);
}

function plan_(cls) {
  const it = DriveApp.getFolderById(PLAN_FOLDER).getFiles();
  let best = null;
  while (it.hasNext()) {
    const f = it.next(), n = f.getName();
    if (n.replace(/\.[^.]+$/, '') === cls && /^image\//.test(f.getMimeType()) && (!best || f.getLastUpdated() > best.getLastUpdated())) best = f;
  }
  if (!best) return '';
  const b = best.getBlob();
  return 'data:' + b.getContentType() + ';base64,' + Utilities.base64Encode(b.getBytes());
}

function answer_(p) {
  let out;
  if (!p || p.key !== PASSWORD) out = { ok: false, error: 'wrong password' };
  else if (p.what === 'plan') out = { ok: true, cls: p.cls, plan: plan_(p.cls) };
  else out = { ok: true, cls: p.cls, names: names_(p.cls) };
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  let p = {};
  try { p = JSON.parse(e.postData.contents); } catch (err) {}
  return answer_(p);
}

function doGet(e) { return answer_(e.parameter); }
