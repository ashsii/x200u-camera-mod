## x200u-camera-mod

`x200u-camera-mod/` is a temporary modification of the stock vivo camera on the user's X200 Ultra. Its log is [WORKLOG.md](WORKLOG.md).

- Read the log before you change anything in `x200u-camera-mod/` or touch the phone. Its section "Rules for working on the phone" lists what can crash the camera or damage the phone.
- **Keep the log detailed and up to date while you work, not only at the end.** Update it after each change to a patch or to the phone, after each test, and whenever you find out something new. The user reads it to follow the work.
- With each update:
  - rewrite "Last updated" and "State" at the top from scratch, never append to them:
    - "Last updated" is a single date and time;
    - "State" says which build is on the phone now, then lists **only the latest changes**: the goal or fix you are working on, its result and what was not tested;
    - delete what "State" said about earlier work, even if it is still true. First make sure that it is in its own section and in "History";
  - correct every section that is no longer true, NOT just only adding text;
  - add a dated line to "History";
  - record test results with the numbers, including failures and what was not tested;
  - tick off or add items in "Open work".
- If a change makes earlier test results invalid, say so in the log.
