using System;
using UnityEngine;

namespace Vitqra
{
    public sealed class VitqraPreview : MonoBehaviour
    {
        private VitqraSettings settings;
        private string query = "", note = "";
        private bool searched;
        private string savedNote;
        private bool confirmReload, confirmDelete;
        private const int NoteLimit = 10000;
        private Vector2 scroll;
        private const string NoteKey = "vitqra.preview.note";

        private void Awake() { settings = VitqraSettings.Load(); note = savedNote = PlayerPrefs.GetString(NoteKey, ""); }
        private void OnGUI()
        {
            if (settings == null) return;
            var l = VitqraStrings.Get(settings.language);
            var previous = GUI.color;
            GUI.color = new Color(.4f, 1f, .95f);
            GUILayout.BeginArea(new Rect(12,12,Mathf.Max(100,Screen.width-24),Mathf.Max(100,Screen.height-24)), GUI.skin.box);
            scroll = GUILayout.BeginScrollView(scroll);
            GUILayout.Label("VITQRA — " + l[20], GUI.skin.box);
            GUI.color = previous;
            GUILayout.Label(l[0]);
            GUILayout.Label(l[1] + ": " + VitqraStrings.DeviceLanguage);
            settings.automaticResearch = GUILayout.Toggle(settings.automaticResearch,l[2]);
            settings.automaticTranslation = GUILayout.Toggle(settings.automaticTranslation,l[3]);
            GUILayout.Label(l[4]);
            settings.provider = "local";
            settings.dailyBudgetCents = 0;
            GUILayout.Label(l[19]);
            GUILayout.Label(l[5]);
            if (GUILayout.Button(l[6])) settings.Save();
            GUILayout.Space(12);
            GUILayout.Label(l[7]);
            for (int i = 14; i < 19; i++) if (GUILayout.Button(l[i])) { query = l[i]; searched = true; }
            string nextQuery = GUILayout.TextField(query, 300);
            if (nextQuery != query) { query = nextQuery; searched = false; }
            if (GUILayout.Button(l[8])) searched = true;
            if (searched) GUILayout.Label(l[9]);
            GUILayout.Space(12);
            GUILayout.Label(l[10]);
            GUI.SetNextControlName(NoteKey);
            string editedNote = GUILayout.TextArea(note, NoteLimit, GUILayout.MinHeight(70));
            if (editedNote != note) confirmReload = confirmDelete = false;
            note = editedNote;
            string status = note == savedNote ? "" : l[22] + " · ";
            GUILayout.Label(status + note.Length + " / " + NoteLimit);
            var key = Event.current;
            if ((confirmDelete || confirmReload) && key.type == EventType.KeyDown && key.keyCode == KeyCode.Escape)
            {
                confirmReload = confirmDelete = false;
                key.Use();
            }
            bool saveShortcut = GUI.GetNameOfFocusedControl() == NoteKey && key.type == EventType.KeyDown &&
                key.keyCode == KeyCode.S && (key.control || key.command) && !key.alt && !key.shift;
            if (saveShortcut) key.Use();
            if (GUILayout.Button(l[11] + " (Ctrl+S / ⌘S)") || saveShortcut) { PlayerPrefs.SetString(NoteKey,note); PlayerPrefs.Save(); savedNote = note; confirmReload = confirmDelete = false; }
            // Keep the button count stable across IMGUI layout and repaint events.
            if (GUILayout.Button(confirmReload ? l[22] + " → " + l[12] + "?" : l[12]))
            {
                confirmDelete = false;
                if (note != savedNote && !confirmReload) confirmReload = true;
                else
                {
                    note = savedNote = PlayerPrefs.GetString(NoteKey, "");
                    confirmReload = false;
                }
            }
            if (GUILayout.Button(confirmDelete ? l[13] + "?" : l[13]))
            {
                confirmReload = false;
                if (!confirmDelete) confirmDelete = true;
                else
                {
                    note = savedNote = "";
                    confirmDelete = false;
                    PlayerPrefs.DeleteKey(NoteKey);
                    PlayerPrefs.Save();
                }
            }
            GUILayout.EndScrollView();
            GUILayout.EndArea();
        }
    }
}
