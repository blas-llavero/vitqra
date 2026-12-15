// Run from the repository root with Node.js. Source-level check, not a Unity UI test.
const assert = require('node:assert/strict');
const source = require('node:fs').readFileSync('UnityStarter/Assets/VITQRA/Scripts/VitqraPreview.cs', 'utf8');
assert.ok(source.includes('if (note != savedNote && !confirmReload) confirmReload = true;'));
assert.ok(source.includes('if (editedNote != note) confirmReload = false;'));
assert.ok(source.includes('savedNote = note; confirmReload = false;'));
assert.ok(source.includes('confirmReload = false; PlayerPrefs.DeleteKey(NoteKey);'));
for (const [note, savedNote, confirmReload, prompt] of [
  ['Sample','Sample',false,false], ['Draft','Sample',false,true],
  ['Draft','Sample',true,false], ['', 'Sample',false,true], ['Draft','',false,true]
]) assert.equal(note != savedNote && !confirmReload, prompt);
