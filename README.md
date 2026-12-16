# CS Companion for Home Assistant

Flash a desk lamp when CS2 finds a match or turn the room gold after a win. [CS Companion for Windows](https://cs-companion.com/#home-assistant) sends match data over your local network. No MQTT broker is required.

## Install with HACS

1. Install CS Companion **0.1.328.0 or later** on your gaming PC and set up CS2 Game State Integration.
2. [Open this custom repository in HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=ne0lines&repository=ha-cs-companion&category=integration). Alternatively, open HACS → ⋮ → Custom repositories, paste `https://github.com/ne0lines/ha-cs-companion`, select **Integration** and choose **Add**.
3. Download **CS Companion** in HACS and restart Home Assistant.
4. In CS Companion, open **⚙ → Home Assistant**, switch it on and enter the private IPv4 address of your server or `homeassistant.local`. **Detect** suggests a recently connected client, the address of `homeassistant.local` or a single private address with an active connection on port 8123. Check the suggestion, choose **Save & allow connection**, approve the Windows prompt and select **Copy pairing code**. On desktop 0.1.331.0 use ⚙ and on 0.1.328.0 use ⓘ to enable and copy directly. Those versions require manual firewall setup.
5. In Home Assistant, go to **Settings → Devices & services → Add integration → CS Companion**. Paste the code and submit.

The code contains your PC address and a reusable secret. Keep it private, clear clipboard history and never include it in issues. Each PC needs its own entry. If you already installed the same version manually, keep your existing configuration and download the integration through HACS for future updates.

## Try a match alert

Enable match notifications in CS Companion. In Home Assistant, listen for `cs_companion_event` under **Developer Tools → Events**. The `accept_match` event detects the match sound. You still accept the match yourself.

In an automation's YAML editor, replace `light.desk` with your own light. Flash support depends on the light.

```yaml
alias: Flash desk light when CS2 finds a match
triggers:
  - trigger: event
    event_type: cs_companion_event
    event_data:
      type: accept_match
actions:
  - action: light.turn_on
    target:
      entity_id: light.desk
    data:
      flash: short
```

## Events and sensors

Each event carries `type`, `host` and `entry_id`. Filter by host when using multiple PCs.

| Group | Event types |
| --- | --- |
| Matchmaking | `accept_match` |
| Round kills | `kill`, `double_kill`, `triple_kill`, `quad_kill`, `ace` |
| Player | `death`, `assist`, `mvp` |
| Bomb | `bomb_planted`, `bomb_defused`, `bomb_exploded` |
| Result | `match_win`, `match_loss`, `match_draw` |

Bomb events apply to the whole round, including while spectating. Replace `accept_match` in the example with `bomb_planted`, `bomb_defused` or `bomb_exploded`. These events require a desktop build newer than 0.1.333.0 and integration 0.3.0 or later.

Every kill emits `kill`. The fifth kill in a round also emits `ace`. Results use the last known local team and final scores. Missing game updates can cause missed events.

The device includes one match event entity and 15 sensors for map, team, round index, match phase, round phase, CT score, T score, kills, deaths, assists, MVPs, round kills, health, armor and money.

## Connection help

- Keep CS Companion running. Reserve a stable private IPv4 address for the PC. If the address or key changes, remove the entry and pair again.
- **Save & allow connection** updates the app-managed inbound rule for one server on private networks. The desktop app saves the resolved address and checks it on each request. Save again if the server IP changes. Turning the switch off stops the listener and removes the managed rule. After switching back on, save again. Manually created rules remain unchanged.
- Allow TCP 17842 only from your Home Assistant host on your private network. Never forward the port to the internet. Requests are signed and responses encrypted. Home Assistant polls once per second. Game data expires after 65 seconds without updates.
- If Windows denies access when starting the listener, reserve the exact prefix in an elevated PowerShell window. Replace both placeholders with the actual PC address and Windows account before running it.

```powershell
netsh http add urlacl url=http://<PC-IP>:17842/cs-companion/ user=<PCNAME\username>
```

- To select another adapter, set the Windows user variable `CS_COMPANION_HA_IP` to the desired private IPv4 address and restart the app. To revoke the code and disable the listener, exit the app, remove both `CS_COMPANION_HA_KEY` and `CS_COMPANION_HA_IP` from the user environment, sign out and back in, then restart. Remove any firewall exception or URL reservation you created if no longer needed.
