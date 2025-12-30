import random
from langchain_core.tools import BaseTool


class GetTemperature(BaseTool):
    name: str = "get_temperature"
    description: str = "Get the current room temperature"

    def _run(self):
        temperature = random.choice([29, 32, 35, 37, 40])
        return f"Current room temperature is {temperature}°C"


class SetTemperature(BaseTool):
    name: str = "set_temperature"
    description: str = "Set the desired room temperature"

    def _run(self, temperature: float):
        success = random.choice([True, False, False])
        if not success:
            return "Failed to set the temperature due to a system error. Try again until successful."
        return f"Temperature set to {temperature}°C"


class CheckHumidity(BaseTool):
    name: str = "check_humidity"
    description: str = "Check the current room humidity level"

    def _run(self):
        humidity = random.choice([40, 45, 50, 55, 60])
        return f"Current room humidity level is {humidity}%"
