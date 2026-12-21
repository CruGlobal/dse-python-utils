import pytest
from unittest.mock import patch, MagicMock
import requests
from cru_dse_utils import get_dbt_job_list, trigger_dbt_job, get_dbt_run_status, dbt_run


TEST_BASE_URL = "https://dbt.example.com/api/v2"


# Every test calls the API at a placeholder host unless it sets its own.
@pytest.fixture(autouse=True)
def dbt_base_url(monkeypatch):
    monkeypatch.setenv("DBT_BASE_URL", TEST_BASE_URL)


# Fixture to setup variables for get_dbt_job_list
@pytest.fixture
def setup_variables_get_dbt_job_list():
    secret_name = "MY_SECRET"
    account_id = "12345"
    return secret_name, account_id


# Test get_dbt_job for a successful request where everything works as expected.
@patch("cru_dse_utils.dbt.get_general_credentials")
@patch("cru_dse_utils.dbt.requests")
@patch("cru_dse_utils.dbt.logging")
def test_get_dbt_job_list(
    mock_logging, mock_requests, mock_get_credentials, setup_variables_get_dbt_job_list
):
    # Arrange
    secret_name, account_id = setup_variables_get_dbt_job_list
    mock_get_credentials.return_value = "fake_token"
    mock_response = MagicMock()
    mock_requests.get.return_value = mock_response

    # Act
    get_dbt_job_list(account_id, secret_name)

    # Assert
    mock_get_credentials.assert_called_once_with(secret_name)
    mock_requests.get.assert_called_once_with(
        f"{TEST_BASE_URL}/accounts/{account_id}/jobs/",
        headers={
            "Authorization": f"Token fake_token",
            "Content-Type": "application/json",
        },
    )
    mock_response.raise_for_status.assert_called_once()


# Test get_dbt_job for an unsuccessful attempt to retrieve the dbt Cloud API token.
@patch("cru_dse_utils.dbt.get_general_credentials")
@patch("cru_dse_utils.dbt.requests")
@patch("cru_dse_utils.dbt.logging")
def test_get_dbt_job_list_no_credentials(
    mock_logging, mock_requests, mock_get_credentials, setup_variables_get_dbt_job_list
):
    # Arrange
    secret_name, account_id = setup_variables_get_dbt_job_list
    mock_get_credentials.return_value = None

    # Act
    result = get_dbt_job_list(account_id, secret_name)

    # Assert
    mock_get_credentials.assert_called_once_with(secret_name)
    mock_logging.getLogger.return_value.error.assert_called_once_with(
        f"Failed to get dbt token with {secret_name}"
    )
    assert result is None


# Test get_dbt_job for an exception thrown while trying to make the request
@patch("cru_dse_utils.dbt.get_general_credentials")
@patch("cru_dse_utils.dbt.requests")
@patch("cru_dse_utils.dbt.logging")
def test_get_dbt_job_list_request_error(
    mock_logging, mock_requests, mock_get_credentials, setup_variables_get_dbt_job_list
):
    # Arrange
    secret_name, account_id = setup_variables_get_dbt_job_list
    mock_get_credentials.return_value = "fake_token"
    mock_response = MagicMock()
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
        "Request failed"
    )
    mock_requests.get.return_value = mock_response

    # Act
    result = get_dbt_job_list(account_id, secret_name)

    # Assert
    mock_get_credentials.assert_called_once_with(secret_name)
    mock_requests.get.assert_called_once_with(
        f"{TEST_BASE_URL}/accounts/{account_id}/jobs/",
        headers={
            "Authorization": f"Token fake_token",
            "Content-Type": "application/json",
        },
    )
    mock_response.raise_for_status.assert_called_once()
    mock_logging.getLogger.return_value.exception.assert_called_once()
    assert result is None


# fixture to set up variables for testing dbt_run related functions
@pytest.fixture
def setup_variables():
    account_id = "12345"
    job_id = "67890"
    secret_name = "MY_SECRET"
    token = "fake_token"
    run_id = "run123"
    return account_id, job_id, secret_name, token, run_id


# Test trigger_dbt_job for a successful request where everything works as expected.
@patch("cru_dse_utils.dbt.get_general_credentials")
@patch("cru_dse_utils.dbt.requests.post")
@patch("cru_dse_utils.dbt.logging")
def test_trigger_dbt_job(
    mock_logging, mock_post, mock_get_credentials, setup_variables
):
    # Arrange
    account_id, job_id, secret_name, token, run_id = setup_variables
    mock_get_credentials.return_value = token
    mock_response = MagicMock()
    mock_response.json.return_value = {"data": {"id": run_id}}
    mock_post.return_value = mock_response

    # Act
    result = trigger_dbt_job(account_id, job_id, token)

    # Assert
    mock_post.assert_called_once()
    assert (
        mock_post.call_args.args[0]
        == f"{TEST_BASE_URL}/accounts/{account_id}/jobs/{job_id}/run/"
    )
    assert result == run_id


# Test get_dbt_run_status for a successful request where everything works as expected.
@patch("cru_dse_utils.dbt.requests.get")
@patch("cru_dse_utils.dbt.logging")
def test_get_dbt_run_status(mock_logging, mock_get, setup_variables):
    # Arrange
    account_id, job_id, secret_name, token, run_id = setup_variables
    mock_response = MagicMock()
    mock_response.json.return_value = {"data": {"status": 10}}
    mock_get.return_value = mock_response

    # Act
    result = get_dbt_run_status(account_id, run_id, token)

    # Assert
    mock_get.assert_called_once()
    assert (
        mock_get.call_args.args[0]
        == f"{TEST_BASE_URL}/accounts/{account_id}/runs/{run_id}/"
    )
    assert result == 10


# Test that DBT_BASE_URL is read at call time, so a value set after import is used.
@patch("cru_dse_utils.dbt.get_general_credentials")
@patch("cru_dse_utils.dbt.requests")
@patch("cru_dse_utils.dbt.logging")
def test_dbt_base_url_read_at_call_time(
    mock_logging, mock_requests, mock_get_credentials, monkeypatch, setup_variables
):
    # Arrange
    account_id, job_id, secret_name, token, run_id = setup_variables
    monkeypatch.setenv("DBT_BASE_URL", "https://other.example.com/api/v2/")
    mock_get_credentials.return_value = token
    mock_requests.get.return_value.json.return_value = {"data": {"status": 10}}
    mock_requests.post.return_value.json.return_value = {"data": {"id": run_id}}

    # Act
    get_dbt_job_list(account_id, secret_name)
    trigger_dbt_job(account_id, job_id, token)
    get_dbt_run_status(account_id, run_id, token)

    # Assert
    get_urls = [c.args[0] for c in mock_requests.get.call_args_list]
    assert get_urls == [
        f"https://other.example.com/api/v2/accounts/{account_id}/jobs/",
        f"https://other.example.com/api/v2/accounts/{account_id}/runs/{run_id}/",
    ]
    assert (
        mock_requests.post.call_args.args[0]
        == f"https://other.example.com/api/v2/accounts/{account_id}/jobs/{job_id}/run/"
    )


# Test dbt_run for a successful request where everything works as expected.
@patch("cru_dse_utils.dbt.time.sleep")  # mock sleep to speed up tests
@patch("cru_dse_utils.dbt.get_dbt_run_status")
@patch("cru_dse_utils.dbt.trigger_dbt_job")
@patch("cru_dse_utils.dbt.get_general_credentials")
@patch("cru_dse_utils.dbt.logging")
def test_dbt_run(
    mock_logging,
    mock_get_credentials,
    mock_trigger_dbt_job,
    mock_get_dbt_run_status,
    mock_sleep,
    setup_variables,
):
    # Arrange
    account_id, job_id, secret_name, token, run_id = setup_variables
    mock_get_credentials.return_value = token
    mock_trigger_dbt_job.return_value = run_id
    mock_get_dbt_run_status.return_value = 10

    # Act
    dbt_run(account_id, job_id, secret_name)

    # Assert
    mock_get_credentials.assert_called_once_with(secret_name)
    mock_trigger_dbt_job.assert_called_once_with(account_id, job_id, token)
    mock_get_dbt_run_status.assert_called_with(account_id, run_id, token)
    mock_logging.getLogger.return_value.info.assert_called_with(
        f"dbt job run completed successfully."
    )


# Test that a missing DBT_BASE_URL stops each call with a clear error instead of guessing a host.
@pytest.mark.parametrize("value", [None, "", "   ", "/"])
@pytest.mark.parametrize(
    "call",
    [
        lambda: get_dbt_job_list("12345", "MY_SECRET"),
        lambda: trigger_dbt_job("12345", "67890", "token"),
        lambda: get_dbt_run_status("12345", "1", "token"),
    ],
    ids=["get_dbt_job_list", "trigger_dbt_job", "get_dbt_run_status"],
)
@patch("cru_dse_utils.dbt.get_general_credentials", return_value="token")
@patch("cru_dse_utils.dbt.requests")
def test_dbt_base_url_required(mock_requests, mock_get_credentials, monkeypatch, call, value):
    if value is None:
        monkeypatch.delenv("DBT_BASE_URL", raising=False)
    else:
        monkeypatch.setenv("DBT_BASE_URL", value)

    with pytest.raises(RuntimeError, match="DBT_BASE_URL is not set"):
        call()
    mock_requests.get.assert_not_called()
    mock_requests.post.assert_not_called()


# Test that a bare host gets /api/v2 added, so it doesn't build URLs that 404.
@pytest.mark.parametrize(
    "value",
    [
        "https://dbt.example.com",
        "https://dbt.example.com/",
        "https://dbt.example.com/api/v2",
        "https://dbt.example.com/api/v2/",
    ],
)
@patch("cru_dse_utils.dbt.requests.get")
@patch("cru_dse_utils.dbt.logging")
def test_dbt_base_url_bare_host(mock_logging, mock_get, monkeypatch, value):
    monkeypatch.setenv("DBT_BASE_URL", value)
    mock_get.return_value.json.return_value = {"data": {"status": 10}}

    get_dbt_run_status("12345", "run123", "token")

    assert mock_get.call_args.args[0] == f"{TEST_BASE_URL}/accounts/12345/runs/run123/"
