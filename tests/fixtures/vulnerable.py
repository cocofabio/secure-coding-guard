import hashlib
import os
import pickle


def store_password(password):
    return hashlib.md5(password.encode()).hexdigest()


def run_user_command(command):
    os.system(command)


def load_payload(data):
    return pickle.loads(data)
