# Portal address comparison data

`location_options.json` is the local, growing snapshot of the State, District,
Taluk, Town/Village, and Street dropdowns observed in the stamping form. When
the app loads a dependent list, it stores every enabled option's displayed
label and portal value together with its parent selections. Duplicate labels
are retained when their portal values differ, which is important for repeated
Town/Village names.

The checked example path in the initial file comes from the Thangam certificate
and the portal confirmation page. It is not a complete statewide export. The
portal's form route could not be reached from the build environment, so the
full list will be populated as the app opens each live address branch.

Do not edit the cached portal values by hand. The active portal dropdown is
always authoritative when filling a form; the cache is for matching,
comparison, and diagnosing address choices.

