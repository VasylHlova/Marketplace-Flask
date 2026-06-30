import json
import pytest


@pytest.mark.unit
def test_websocket_connect_disconnect(manager, mocker):
    ws1 = mocker.MagicMock()
    ws2 = mocker.MagicMock()
    manager.connect(ws1, "room_1", "user_1")
    assert "room_1" in manager.active_connections
    assert "user_1" in manager.active_connections["room_1"]
    assert ws1 in manager.active_connections["room_1"]["user_1"]
    manager.connect(ws2, "room_1", "user_2")
    manager.broadcast_to_room("room_1", {"msg": "hello"})
    
    expected_msg = json.dumps({"msg": "hello"})
    ws1.send.assert_called_once_with(expected_msg)
    ws2.send.assert_called_once_with(expected_msg)
    
    manager.disconnect(ws1, "room_1", "user_1")
    assert "user_1" not in manager.active_connections["room_1"]
    assert "user_2" in manager.active_connections["room_1"]
    manager.disconnect(ws2, "room_1", "user_2")
    assert "room_1" not in manager.active_connections

