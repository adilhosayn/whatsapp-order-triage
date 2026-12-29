"""Start the demo with the trained model. Usage: python3 run_with_model.py [port]"""
from model.predict import load_classifier
from run import main

if __name__ == "__main__":
    main(load_classifier())
