# Google Home and remote access

The thermostat works locally through Home Assistant. Voice control is optional. The thermostat uses one temperature entity, and you can also share that same reading and humidity with Google as individual sensors. Google Home may display different controls for different device types.

Start with the [bench checklist](checks.md). Keep the relay contacts isolated. Leave **Test LED**, **Demo Timeout** and the reset button out of Google Home. To share readings only, omit the thermostat too.

## Choose one linking method

- **Home Assistant Cloud** — In Home Assistant, connect Google Assistant through Home Assistant Cloud. Select the entities to expose in the voice assistant settings, then link the Home Assistant Cloud service from the Google Home app. Skip the manual configuration below.
- **Manual cloud-to-cloud integration** — This is the project's approach. It requires a Google developer project and HTTPS access to Home Assistant. The [official integration guide](https://www.home-assistant.io/integrations/google_assistant/) covers account permissions, key creation and the latest console screens.

## Manual setup

1. In the [Google Home Developer Console](https://console.home.google.com/), create a project. Copy the project ID from beneath its display name. Add a Cloud-to-cloud integration and supply the requested device types, name and icon.
2. Fill the account-linking fields using the table below. Replace `PROJECT_ID` with that ID. Substitute your own HTTPS origin for `https://ha.example.org`, including the port if needed. Supply a private client-secret value and save the draft.
3. In the matching Google Cloud project, follow the official guide to create a service account and download a JSON key. Enable the HomeGraph API for that project.
4. Put the key in the private Home Assistant config directory under the name `SERVICE_ACCOUNT.json`. With the example Compose setup this is `homeassistant/SERVICE_ACCOUNT.json`. Limit access to the service and administrator. In **Home Assistant's** own `secrets.yaml`, add a line of the form `google_assistant_project_id: "your-project-id"`. ESPHome has a separate secrets file.
5. Merge the [Google Assistant example](../home-assistant/google-assistant.example.yaml) into Home Assistant's `configuration.yaml`. Replace all three entity IDs with the ones in Developer Tools. The example sets `expose_by_default: false`. Keep a single `google_assistant` section. Check the configuration and restart Home Assistant.
6. In the **Google Home app** on the phone, use the same Google account as the project. Add a device through **Works with Google Home**. Look for **[test]** followed by the integration name. Sign in to Home Assistant when prompted, return to Google Home and assign the devices to a room.
7. After changes to the exposed entities, restart Home Assistant if needed and run `google_assistant.request_sync` under **Developer Tools → Actions**. Check that the raw switch and reset button are absent.

| Developer Console field | Example value |
| --- | --- |
| OAuth client ID | `https://oauth-redirect.googleusercontent.com/r/PROJECT_ID` |
| Authorization URL | `https://ha.example.org/auth/authorize` |
| Token URL | `https://ha.example.org/auth/token` |
| Cloud fulfillment URL | `https://ha.example.org/api/google_assistant` |
| Scopes | `email` and `name` as two entries |
| HTTP Basic authentication checkbox | Leave unchecked |
| App Flip and local fulfillment | Leave disabled for this setup |

## Private dashboards and public endpoints

This project used [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve) to access its private dashboards. The [SSH tunnel](setup.md#2-start-a-fresh-linux-host) also works for dashboard access. Keep ESPHome Device Builder private.

With a split setup, the phone must be able to reach the authorization URL and load the Home Assistant login page. Google's servers must reach the token and fulfillment URLs through publicly accessible HTTPS with a matching certificate. These URLs may use a different port from the private dashboard. A phone on the private network may resolve the same hostname differently from Google.

[Tailscale Funnel](https://tailscale.com/docs/features/tailscale-funnel) makes configured routes public. Review exposed paths and Home Assistant's [reverse proxy settings](https://www.home-assistant.io/integrations/http/) before enabling any routes. The supplied Compose file does not create a public tunnel.

## If linking stalls

| What you see | Where to look |
| --- | --- |
| **Unlinked Action** in the Test Suite | Finish the account link on the phone under Works with Google Home. Check that both Google accounts match. |
| **Failed to link** after signing in | Check the project ID, hostname, port and TLS certificate for each URL. A different service on the same port can return the wrong certificate. Keep certificate verification enabled. |
| Linked but no thermostat | Confirm the local climate entity exists and matches the allowlist, reload the configuration and request a sync. |
| Temperature appears but humidity is missing | Check that the humidity entity has a numeric value and the humidity device class. Verify its exact ID in the allowlist. |
