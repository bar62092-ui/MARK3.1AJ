import subprocess
import platform


class MediaControl:
    """Controle de mídia do sistema."""

    def __init__(self):
        self.os_type = platform.system()

    def set_volume(self, level):
        """Define volume do sistema (0-100)."""
        level = max(0, min(100, int(level)))
        try:
            if self.os_type == "Windows":
                # Usa nircmd se disponível, senão PowerShell
                ps_cmd = f'''
                $vol = {level / 100};
                $obj = New-Object -ComObject WScript.Shell;
                1..50 | ForEach-Object {{ $obj.SendKeys([char]174) }};
                1..{level // 2} | ForEach-Object {{ $obj.SendKeys([char]175) }}
                '''
                subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True)
            elif self.os_type == "Darwin":  # macOS
                subprocess.run(["osascript", "-e", f"set volume output volume {level}"])
            elif self.os_type == "Linux":
                subprocess.run(["amixer", "set", "Master", f"{level}%"], capture_output=True)
            return {"status": f"Volume ajustado para {level}%."}
        except Exception as e:
            return {"error": f"Falha ao ajustar volume: {str(e)}"}

    def play_pause(self):
        """Toggle play/pause."""
        try:
            if self.os_type == "Windows":
                subprocess.run(["powershell", "-Command",
                    "(New-Object -ComObject WScript.Shell).SendKeys([char]179)"], capture_output=True)
            elif self.os_type == "Darwin":
                subprocess.run(["osascript", "-e", 'tell application "System Events" to key code 49'])
            return {"status": "Play/Pause executado."}
        except Exception as e:
            return {"error": str(e)}