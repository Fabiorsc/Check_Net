import subprocess


class RunnerWindows:

  @staticmethod
  def run_cmd(args, timeout=15):
    proc = subprocess.run(
        args,
        capture_output=True,
        text=True,
        encoding="cp1252",
        errors="replace",
        timeout=timeout,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    return proc.stdout.strip()

  @classmethod
  def run_ps(cls, ps_command, timeout=15):
    return cls.run_cmd(
        ["powershell", "-NoProfile", "-Command", ps_command], timeout=timeout
    )