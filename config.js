// Configuration of the experiment web app.
const CONFIG = {
  // URL of the Google Apps Script web app that stores the results (see apps_script.gs and README.md).
  // Leave empty while testing locally: the data is then only offered as a CSV download at the end.
  ENDPOINT_URL: "https://script.google.com/macros/s/AKfycbxutHS86d8vh5YVDzfyL2_h6sAzXkPxYa0ffMZ0mSKG5ywPpQzfV6Kbv651JnAdoXR7/exec",

  // Minimum browser window width (px). Narrower windows (phones) cannot start the experiment,
  // because the side-by-side layout would be unreadable there.
  MIN_WIDTH: 1000,
};
