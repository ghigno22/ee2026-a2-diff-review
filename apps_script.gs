/**
 * Google Apps Script that receives the results of the experiment and stores them in the Google Sheet
 * it is attached to. One row per participant in the sheet "participants", one row per task in "trials".
 * Setup instructions: see README.md.
 */
function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);                       // avoid two participants writing at the same time
  try {
    const data = JSON.parse(e.postData.contents);
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    appendRows_(ss, "participants", [data.participant]);
    appendRows_(ss, "trials", data.trials);
    return json_({ ok: true });
  } catch (err) {
    return json_({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}

function doGet() {
  return json_({ ok: true, message: "Endpoint is running" });
}

function appendRows_(ss, name, rows) {
  if (!rows || !rows.length) return;
  const sheet = ss.getSheetByName(name) || ss.insertSheet(name);
  let header = sheet.getLastRow() > 0 ? sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0] : [];
  // Add any new column names (the first participant creates the header).
  Object.keys(rows[0]).forEach(function (k) { if (header.indexOf(k) < 0) header.push(k); });
  sheet.getRange(1, 1, 1, header.length).setValues([header]);
  const values = rows.map(function (r) { return header.map(function (h) { return r[h] === undefined ? "" : r[h]; }); });
  sheet.getRange(sheet.getLastRow() + 1, 1, values.length, header.length).setValues(values);
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
