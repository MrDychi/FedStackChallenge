import os
import time
import pytest
import pandas as pd

from pathlib import Path

from assignment2.processor import OrderProcessor

@pytest.fixture
def processor():
    return OrderProcessor()

@pytest.fixture
def test_file():
    return "tests/sample_data.txt"

@pytest.fixture
def processed_processor(processor, test_file):
    processor.process_data_file(test_file)
    return processor


def test_process_data_file(processor, test_file):
    processor.process_data_file(test_file)

    # assert all class tables are not none and not empty tables
    assert isinstance(processor.original_data, pd.DataFrame)
    assert processor.original_data.empty == False
    assert processor.valid_format == True
    assert isinstance(processor.cleaned_data, pd.DataFrame)
    assert processor.cleaned_data.empty == False
    assert isinstance(processor.invalid_data, pd.DataFrame)
    assert processor.invalid_data.empty == False
    assert isinstance(processor.processed_data, pd.DataFrame)
    assert processor.processed_data.empty == False
    assert isinstance(processor.summarized_data, pd.DataFrame)
    assert processor.summarized_data.empty == False

def test_generate_report(processed_processor):
    cwd = os.getcwd()
    assignment_dir = os.path.join(Path(__file__).parent.parent,"assignment2")
    # move to assignment2
    os.chdir(assignment_dir)

    # track current state of directory
    files = os.listdir(".")
    error_logs = [file for file in files if file.startswith("error_") and file.endswith(".log")]
    error_log_count = len(error_logs)
    report_files = [file for file in files if file.startswith("report_") and file.endswith(".pdf")]
    report_file_count = len(report_files)

    # perform test
    processed_processor.generate_report()

    # track new state of directory
    new_files = os.listdir(".")
    new_report_files = [file for file in new_files if file.startswith("report_") and file.endswith(".pdf")]
    new_report_file_count = len(new_report_files)
    new_error_logs = [file for file in new_files if file.startswith("error_") and file.endswith(".log")]
    new_error_log_count = len(new_error_logs)
    
    # make assertions
    assert report_file_count + 1 == new_report_file_count

    # delete newly created files
    new_report = os.path.join(assignment_dir, str(next(iter(set(new_report_files)-set(report_files)))))
    new_error = (set(new_error_logs)-set(error_logs))
    if new_error:
        new_error = str(next(iter(new_error)))
    assert os.path.exists(new_report) == True
    os.remove(new_report)
    assert os.path.exists(new_report) == False
    if new_error:
        new_error = os.path.join(assignment_dir, new_error)
        assert os.path.exists(new_error) == True
        os.remove(new_error)
        assert os.path.exists(new_error) == False
    os.chdir(cwd)



