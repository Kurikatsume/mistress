# Mistress 0.6: Ambient Intelligence

The opt-in local listener uses Vosk with bounded in-memory audio, final
recognition results, confidence thresholds and a leading activation word.
An isolated wake dependency directory leaves the existing Voice dependencies
untouched. No audio is stored or routed to the cloud by the listener.
This is streaming speech recognition, not a dedicated trained wake-word model.
It is not speaker authentication. During TTS only the stop command is accepted;
during work other voice actions are paused. A tray menu allows explicit exit,
mute and speech stop. Closing the main application still exits.

Deterministic routing maps exact phrases to existing allowlisted actions.
Recognized explicit thinking, knowledge and personal intents may refine the
utterance with local Whisper; refinement cannot change the route to a device
action. Personal voice use requires session consent. The existing private
profile and device configuration remain local. Ollama starts on demand using
its owned local service and a two-minute model keep-alive. Clock and ordinary
light commands do not start inference.

Optional HA reverse bridge uses an input_button and input_text via the
existing configured API. The first button state is a baseline to avoid replay.
Only stop and generic status are exchanged; no arbitrary commands, microphone
activation or LLM endpoint is exposed. Status may be stale after a crash.

The installer compares exact prior code hashes, records a code/config
transaction and verifies all installed hashes. Models and data are untouched;
the additional model stays in the external model folder. No service is
installed or started on the Raspberry Pi. No repository changes.
Windows runtime acceptance is required; automated tests are local simulations.
