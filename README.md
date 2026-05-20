# ultimatum_game

An oTree app implementing an ultimatum game task. Subjects act as both proposers and responders across multiple rounds, with roles randomly assigned for payment.

## Features

- **Dual roles**: Subjects make proposals and acceptance decisions (at 50% and 80% thresholds)
- **YAML-configured**: Endowment, task name, and display options defined via config files
- **Slider interface**: Interactive slider for proposal amounts
- **Random role assignment**: Proposer or receiver role randomly selected for final payment
- **Config override**: Project-level configs override local app configs
- **Video instructions**: Support for embedded instruction videos

## Setup

```python
SESSION_CONFIGS = [
    dict(
        name='ultimatum',
        app_sequence=['intro_task', 'ultimatum_game', 'final_page'],
        num_demo_participants=1,
    ),
]
```

Configure via YAML files in `configs/general/`.

## Author

Brian Albert Monroe
