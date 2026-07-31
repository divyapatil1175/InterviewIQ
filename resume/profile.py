import json
import os


class ProfileManager:

    def save(self, profile, filename):

        os.makedirs("data/parsed", exist_ok=True)

        filepath = f"data/parsed/{filename}.json"

        with open(filepath, "w", encoding="utf-8") as f:

            json.dump(
                profile.model_dump(),
                f,
                indent=4,
                ensure_ascii=False
            )

        return filepath