from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, model_validator

app = FastAPI()


class Rules(BaseModel):
    target: int | float
    weight: int | float
    base_score: int | float


class ScoreData(BaseModel):
    values: dict[str, int | float]
    rules: dict[str, Rules]

    @model_validator(mode='after')
    def validate_keys(self):
        for key in self.values:
            if key not in self.rules:
                raise ValueError('One or more rules not found for values provided.')
        return self


@app.post("/calculate-score")
def calculate_score(data: ScoreData):
    """
    Applies rules to provided values to generate scores
    """
    values = data.values
    rules = data.rules
    scores = dict()
    breakdown = dict()
    total = 0

    for name, value in values.items():
        ruleset = rules[name]
        bonus = (value - ruleset.target) * ruleset.weight
        if bonus >= 0:
            base_score = ruleset.base_score
        else:
            base_score = 0

        score = {
            "base_score": base_score,
            "bonus": bonus,
        }
        breakdown[name] = score
        total += base_score + bonus

    scores["total"] = total
    scores["breakdown"] = breakdown

    return scores
