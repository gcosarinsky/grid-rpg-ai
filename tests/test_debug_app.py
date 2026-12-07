import json
from pathlib import Path

import streamlit as st
from streamlit.testing.v1 import AppTest

import grid_rpg_ai.llm as llm
import grid_rpg_ai.render as render
import grid_rpg_ai.data.objectives as objectives


APP_PATH = str(Path(__file__).resolve().parents[1] / "examples" / "debug_app.py")


def click_button(app, label):
    next(button for button in app.button if button.label == label).click().run()


def test_objective_is_stable_localized_and_reselected_on_reset(monkeypatch):
    monkeypatch.setattr(llm, "list_ollama_models", lambda: ["local:latest"])
    chosen = iter(("sanctuary", "tower"))
    monkeypatch.setattr(objectives, "choice", lambda options: next(chosen))
    prompts = []
    monkeypatch.setattr(
        llm.OllamaProvider, "generate", lambda provider, prompt: prompts.append(prompt) or "Narration"
    )

    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    assert app.session_state["game_state"].objective_id == "sanctuary"
    assert any(objectives.OBJECTIVES["sanctuary"]["en"] in item.value for item in app.markdown)

    app.selectbox(key="language").select("es").run()
    assert app.session_state["game_state"].objective_id == "sanctuary"
    assert any(objectives.OBJECTIVES["sanctuary"]["es"] in item.value for item in app.markdown)
    app.checkbox(key="narration_enabled").check().run()
    app.checkbox(key="events_enabled").uncheck().run()
    click_button(app, "➡️")
    assert objectives.OBJECTIVES["sanctuary"]["es"] in prompts[-1]

    click_button(app, "Reiniciar partida")
    assert not app.exception
    assert app.session_state["game_state"].objective_id == "tower"
    assert any(objectives.OBJECTIVES["tower"]["es"] in item.value for item in app.markdown)


def test_selected_objective_sprite_is_used_after_reset(monkeypatch):
    monkeypatch.setattr(llm, "list_ollama_models", lambda: [])
    chosen = iter(("sanctuary", "tower"))
    monkeypatch.setattr(objectives, "choice", lambda options: next(chosen))
    sprites = []
    original_render = render.render_frame

    def capture_frame(*args, **kwargs):
        sprites.append(kwargs["goal_sprite"].copy())
        return original_render(*args, **kwargs)

    monkeypatch.setattr(render, "render_frame", capture_frame)
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    assert sprites[-1].tobytes() == render.make_objective_sprite("sanctuary").tobytes()
    click_button(app, "Reset game")
    assert not app.exception
    assert sprites[-1].tobytes() == render.make_objective_sprite("tower").tobytes()


def test_generated_map_load_failure_is_reported(monkeypatch):
    monkeypatch.setattr(llm, "list_ollama_models", lambda: [])
    st.cache_data.clear()

    def fail(*args, **kwargs):
        raise FileNotFoundError("missing map image")

    monkeypatch.setattr(render, "load_map_image", fail)
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    app.radio(key="map_style").set_value("generated_map").run()

    assert not app.exception
    assert any("missing map image" in error.value for error in app.error)


def test_map_styles_preserve_game_state_and_render_generated_image(monkeypatch):
    monkeypatch.setattr(llm, "list_ollama_models", lambda: [])
    frames = []
    original_render = render.render_frame

    def capture_frame(base_map, *args, **kwargs):
        frames.append(base_map.copy())
        return original_render(base_map, *args, **kwargs)

    monkeypatch.setattr(render, "render_frame", capture_frame)
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    app.checkbox(key="events_enabled").uncheck().run()
    click_button(app, "➡️")
    assert app.session_state["game_state"].player_pos == (1, 0)
    assert app.session_state["game_state"].turn == 1
    colors = frames[-1]

    app.radio(key="map_style").set_value("images").run()
    assert not app.exception
    tiles = frames[-1]

    app.radio(key="map_style").set_value("generated_map").run()
    assert not app.exception
    generated = frames[-1]
    path = Path(__file__).resolve().parents[1] / "grid_rpg_ai" / "assets" / "ai_gen_default_map.png"
    assert generated.tobytes() == render.load_map_image(path, 10, 10).tobytes()
    assert generated.tobytes() != colors.tobytes()
    assert generated.tobytes() != tiles.tobytes()
    assert app.session_state["game_state"].player_pos == (1, 0)
    assert app.session_state["game_state"].turn == 1
    assert any("logical terrain" in caption.value for caption in app.caption)

    app.selectbox(key="language").select("es").run()
    assert not app.exception
    assert app.radio(key="map_style").value == "generated_map"
    assert any("terreno lógico" in caption.value for caption in app.caption)


def test_grid_toggle_changes_render_without_resetting_game(monkeypatch):
    monkeypatch.setattr(llm, "list_ollama_models", lambda: [])
    frames = []
    original_render = render.render_frame

    def capture_frame(*args, **kwargs):
        frame = original_render(*args, **kwargs)
        frames.append(frame)
        return frame

    monkeypatch.setattr(render, "render_frame", capture_frame)
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    app.checkbox(key="events_enabled").uncheck().run()
    app.checkbox(key="fog_enabled").uncheck().run()
    click_button(app, "➡️")
    app.radio(key="map_style").set_value("generated_map").run()
    without_grid = frames[-1]

    app.checkbox(key="show_grid").check().run()
    assert not app.exception
    with_grid = frames[-1]
    assert with_grid.getpixel((32, 100)) != without_grid.getpixel((32, 100))
    assert with_grid.getpixel((33, 100)) == without_grid.getpixel((33, 100))
    assert app.session_state["game_state"].player_pos == (1, 0)
    assert app.session_state["game_state"].turn == 1

    app.selectbox(key="language").select("es").run()
    assert app.checkbox(key="show_grid").value
    assert app.checkbox(key="show_grid").label == "Mostrar cuadrícula"


def test_narration_uses_selected_model_only_for_moves(monkeypatch):
    calls = []
    monkeypatch.setattr(llm, "list_ollama_models", lambda: ["one:latest", "two:latest"])

    def generate(provider, prompt):
        calls.append((provider.model, prompt))
        return "Una senda se abre ante ti."

    monkeypatch.setattr(llm.OllamaProvider, "generate", generate)
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    assert not app.exception
    assert app.selectbox(key="ollama_model").options == ["one:latest", "two:latest"]
    assert calls == []

    app.selectbox(key="ollama_model").select("two:latest").run()
    app.checkbox(key="narration_enabled").check().run()
    app.checkbox(key="events_enabled").uncheck().run()
    assert calls == []
    click_button(app, "➡️")

    assert not app.exception
    assert len(calls) == 1
    assert calls[0][0] == "two:latest"
    assert "Final position: (1, 0)" in calls[0][1]
    assert "Una senda se abre ante ti." in app.session_state["narration_response"].text
    assert app.session_state["game_state"].turn == 1

    app.slider[0].set_value(3).run()
    assert len(calls) == 1
    click_button(app, "Reset game")
    assert app.session_state["narration_response"] is None


def test_unavailable_ollama_falls_back_and_start_refreshes_models(monkeypatch):
    def unavailable():
        raise llm.OllamaUnavailable("offline")

    monkeypatch.setattr(llm, "list_ollama_models", unavailable)
    monkeypatch.setattr(llm, "start_ollama", lambda: ["local:latest"])
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    assert not app.exception
    assert any("offline" in warning.value for warning in app.warning)

    app.checkbox(key="narration_enabled").check().run()
    click_button(app, "➡️")
    assert app.session_state["game_state"].turn == 1
    assert app.session_state["narration_response"].used_fallback
    assert any("deterministic fallback" in warning.value for warning in app.warning)

    app.button(key="ollama_start").click().run()
    assert not app.exception
    assert app.selectbox(key="ollama_model").options == ["local:latest"]
    assert app.selectbox(key="ollama_model").value == "local:latest"


def test_failed_narration_preserves_turn_and_surfaces_error(monkeypatch):
    monkeypatch.setattr(llm, "list_ollama_models", lambda: ["local:latest"])

    def fail(provider, prompt):
        raise llm.NarrationError("model failure")

    monkeypatch.setattr(llm.OllamaProvider, "generate", fail)
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    app.checkbox(key="narration_enabled").check().run()
    click_button(app, "➡️")

    assert not app.exception
    assert app.session_state["game_state"].turn == 1
    assert app.session_state["narration_response"].used_fallback
    assert any("model failure" in warning.value for warning in app.warning)


def test_narration_history_records_exact_exchanges_and_downloads(monkeypatch):
    calls = []
    downloads = []
    monkeypatch.setattr(llm, "list_ollama_models", lambda: ["local:latest"])

    def generate(provider, prompt):
        calls.append(prompt)
        return "  Narración con acentos.  "

    def download(label, data, **kwargs):
        downloads.append((label, data, kwargs))

    monkeypatch.setattr(llm.OllamaProvider, "generate", generate)
    monkeypatch.setattr(st, "download_button", download)
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    assert downloads[-1][2]["disabled"]
    app.checkbox(key="narration_enabled").check().run()
    app.checkbox(key="events_enabled").uncheck().run()
    click_button(app, "➡️")
    assert app.session_state["narration_history"] == []

    app.checkbox(key="record_narration_history").check().run()
    click_button(app, "➡️")
    history = app.session_state["narration_history"]
    assert history == [{
        "turn": 2,
        "provider": "Ollama",
        "model": "local:latest",
        "prompt": calls[-1],
        "response": "  Narración con acentos.  ",
    }]
    assert not downloads[-1][2]["disabled"]
    assert downloads[-1][2]["mime"] == "application/json"
    assert json.loads(downloads[-1][1]) == history
    app.checkbox(key="record_narration_history").uncheck().run()
    click_button(app, "⬅️")
    click_button(app, "Reset game")
    assert app.session_state["narration_history"] == history
    assert not app.exception


def test_narration_history_is_session_local_and_excludes_failed_requests_and_keys(monkeypatch):
    monkeypatch.setattr(llm, "list_ollama_models", lambda: [])
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    app.selectbox(key="narration_provider").select("Gemini").run()
    app.text_input(key="gemini_session_key").set_value("test-secret-key").run()
    app.checkbox(key="narration_enabled").check().run()
    app.checkbox(key="record_narration_history").check().run()

    def fail(provider, prompt):
        raise llm.NarrationError("model failure")

    monkeypatch.setattr(llm.GeminiProvider, "generate", fail)
    click_button(app, "➡️")
    assert app.session_state["narration_history"] == []
    assert any("model failure" in warning.value for warning in app.warning)

    monkeypatch.setattr(llm.GeminiProvider, "generate", lambda provider, prompt: " ")
    click_button(app, "➡️")
    assert app.session_state["narration_history"] == []
    assert app.session_state["narration_response"].used_fallback

    monkeypatch.setattr(llm.GeminiProvider, "generate", lambda provider, prompt: "Respuesta")
    click_button(app, "➡️")
    history = app.session_state["narration_history"]
    assert history[0]["provider"] == "Gemini"
    assert history[0]["response"] == "Respuesta"
    assert "test-secret-key" not in json.dumps(history)
    other = AppTest.from_file(APP_PATH, default_timeout=10).run()
    assert other.session_state["narration_history"] == []
    assert not app.exception


def test_refresh_updates_model_selector_and_handles_empty_list(monkeypatch):
    installed = ["first:latest", "second:latest"]
    monkeypatch.setattr(llm, "list_ollama_models", lambda: installed.copy())
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    app.selectbox(key="ollama_model").select("second:latest").run()

    installed[:] = ["first:latest", "third:latest"]
    app.button(key="ollama_check").click().run()
    assert not app.exception
    assert app.selectbox(key="ollama_model").options == installed
    assert app.selectbox(key="ollama_model").value == "first:latest"

    installed.clear()
    app.button(key="ollama_check").click().run()
    assert not app.exception
    assert app.selectbox(key="ollama_model").disabled
    assert any("No models are installed" in info.value for info in app.info)


def test_gemini_session_key_and_selected_provider(monkeypatch):
    calls = []
    monkeypatch.setattr(llm, "list_ollama_models", lambda: ["local:latest"])

    def generate(provider, prompt):
        calls.append((provider.api_key, provider.model, prompt))
        return "Una senda aparece entre la hierba."

    monkeypatch.setattr(llm.GeminiProvider, "generate", generate)
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    app.selectbox(key="narration_provider").select("Gemini").run()
    assert not app.exception
    assert any("Google" in info.value and "charges" in info.value for info in app.info)
    app.text_input(key="gemini_session_key").set_value("test-key").run()
    app.text_input(key="gemini_model").set_value("gemini-test").run()
    app.checkbox(key="narration_enabled").check().run()
    app.checkbox(key="events_enabled").uncheck().run()
    assert calls == []
    click_button(app, "➡️")

    assert not app.exception
    assert len(calls) == 1
    assert calls[0][0:2] == ("test-key", "gemini-test")
    assert "Final position: (1, 0)" in calls[0][2]
    assert app.session_state["narration_response"].text == "Una senda aparece entre la hierba."
    click_button(app, "Clear session key")
    assert app.text_input(key="gemini_session_key").value == ""
    assert len(calls) == 1


def test_gemini_missing_key_preserves_turn_without_network(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(llm, "list_ollama_models", lambda: [])

    def fail_if_called(*args, **kwargs):
        raise AssertionError("Gemini must not be called without a key")

    monkeypatch.setattr(llm.GeminiProvider, "generate", fail_if_called)
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    app.selectbox(key="narration_provider").select("Gemini").run()
    app.checkbox(key="narration_enabled").check().run()
    click_button(app, "➡️")
    assert not app.exception
    assert app.session_state["game_state"].turn == 1
    assert app.session_state["narration_response"].used_fallback
    assert any("API key" in warning.value for warning in app.warning)


def test_gemini_server_key_requires_explicit_selection(monkeypatch):
    calls = []
    monkeypatch.setenv("GEMINI_API_KEY", "server-test-key")
    monkeypatch.setattr(llm, "list_ollama_models", lambda: [])

    def generate(provider, prompt):
        calls.append(provider.api_key)
        return "A breeze greets you."

    monkeypatch.setattr(llm.GeminiProvider, "generate", generate)
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    app.selectbox(key="narration_provider").select("Gemini").run()
    app.checkbox(key="narration_enabled").check().run()
    click_button(app, "➡️")
    assert calls == []

    app.radio(key="gemini_key_source").set_value("server").run()
    assert any("anyone" in warning.value for warning in app.warning)
    click_button(app, "➡️")
    assert not app.exception
    assert calls == ["server-test-key"]


def test_gemini_session_keys_are_not_shared_between_sessions(monkeypatch):
    monkeypatch.setattr(llm, "list_ollama_models", lambda: [])
    first = AppTest.from_file(APP_PATH, default_timeout=10).run()
    first.selectbox(key="narration_provider").select("Gemini").run()
    first.text_input(key="gemini_session_key").set_value("test-key").run()
    second = AppTest.from_file(APP_PATH, default_timeout=10).run()
    second.selectbox(key="narration_provider").select("Gemini").run()
    assert second.text_input(key="gemini_session_key").value == ""


def test_gemini_can_use_streamlit_server_secret(monkeypatch):
    calls = []
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(st, "secrets", {"GEMINI_API_KEY": "configured-test-key"})
    monkeypatch.setattr(llm, "list_ollama_models", lambda: [])

    def generate(provider, prompt):
        calls.append(provider.api_key)
        return "The grass moves."

    monkeypatch.setattr(llm.GeminiProvider, "generate", generate)
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    app.selectbox(key="narration_provider").select("Gemini").run()
    app.radio(key="gemini_key_source").set_value("server").run()
    app.checkbox(key="narration_enabled").check().run()
    click_button(app, "➡️")

    assert not app.exception
    assert calls == ["configured-test-key"]
    assert all("configured-test-key" not in element.value for element in app.markdown)


def test_gemini_failure_does_not_fall_back_to_ollama(monkeypatch):
    calls = []
    monkeypatch.setattr(llm, "list_ollama_models", lambda: ["local:latest"])

    def fail_gemini(provider, prompt):
        raise llm.NarrationError("Gemini returned HTTP 403.")

    def call_ollama(provider, prompt):
        calls.append(prompt)
        return "unexpected"

    monkeypatch.setattr(llm.GeminiProvider, "generate", fail_gemini)
    monkeypatch.setattr(llm.OllamaProvider, "generate", call_ollama)
    app = AppTest.from_file(APP_PATH, default_timeout=10).run()
    app.selectbox(key="narration_provider").select("Gemini").run()
    app.text_input(key="gemini_session_key").set_value("test-key").run()
    app.checkbox(key="narration_enabled").check().run()
    click_button(app, "➡️")
    assert app.session_state["game_state"].turn == 1
    assert app.session_state["narration_response"].used_fallback
    assert any("HTTP 403" in warning.value for warning in app.warning)
    assert calls == []
