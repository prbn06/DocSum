# Contributing

Contributions are welcome! Here's how to get started:

1. Fork the repo and clone it locally
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```
3. Create a new branch for your change:
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. Make your changes and add tests in the `tests/` folder if applicable
5. Run tests before submitting:
   ```bash
   pytest tests/
   ```
6. Open a pull request with a clear description of what you changed and why
