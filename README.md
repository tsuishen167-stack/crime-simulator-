# crime-simulator

# Fictional City Crime Simulation (Prototype)

A prototype for watching how the number of crimes, wrongful convictions,
and violent offenders changes when you change the weight of punishment
in a fictional city of 10,000 fictional creatures.

The residents of this city are not humans. They are fictional creatures
very much like humans. Only the rules of crime and punishment are
borrowed — the setting is complete fiction.

## Design notes
- 10,000 residents. 4% of them (400) are born with a criminal tendency.
- Punishment comes in 3 levels: Light / Heavy / Death for all.
- The police have a hesitation value: the heavier the punishment,
  the more they hesitate to arrest.
- There is an investigation error rate: the heavier the punishment,
  the greater the harm done by a wrongful conviction.

## Files
- `original_sim.py` — the original prototype, kept as-is
- `app.py` — the Streamlit version (same model, adjustable settings)

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
