from unittest.mock import Mock, patch

import pytest
import requests

from parking_permits.services.kami import (
    get_wfs_result,
    parse_street_data,
    search_address,
)


class TestKamiService:
    @pytest.mark.parametrize(
        "function, args",
        [
            (get_wfs_result, ()),
            (search_address, ("Mannerheimintie",)),
        ],
    )
    def test_non_success_response_raises_http_error(self, function, args):
        response = Mock(
            status_code=500,
            content=(
                b"<ows:ExceptionReport><ows:Exception>"
                b"<ows:ExceptionText>KAMI unavailable</ows:ExceptionText>"
                b"</ows:Exception></ows:ExceptionReport>"
            ),
        )

        with patch("parking_permits.services.kami.requests.get", return_value=response):
            with pytest.raises(requests.HTTPError, match="KAMI unavailable") as exc:
                function(*args)

        assert exc.value.response is response

    @pytest.mark.parametrize(
        "street_address, street_name, street_number, apartment",
        [
            ("", "", "", ""),
            ("Mannerheimintie", "Mannerheimintie", "", ""),
            ("Mannerheimintie 2", "Mannerheimintie", "2", ""),
            ("Mannerheimintie 2 A 7", "Mannerheimintie", "2", "A 7"),
            ("Mannerheimintie 4-5", "Mannerheimintie", "4-5", ""),
            ("Mannerheimintie 2 as. 3", "Mannerheimintie", "2", "as. 3"),
            ("Mannerheimintie 5-7 A 3", "Mannerheimintie", "5-7", "A 3"),
            ("Mannerheimintie 6a B 10", "Mannerheimintie", "6a", "B 10"),
            ("Mannerheimintie 5-7b A 10", "Mannerheimintie", "5-7b", "A 10"),
            ("Mannerheimintie 20/4", "Mannerheimintie", "20/4", ""),
            ("Mannerheimintie 2 B 15a", "Mannerheimintie", "2", "B 15a"),
            ("Itäinen puistotie 3", "Itäinen puistotie", "3", ""),
            ("Itäinen puistotie 5a B 14c", "Itäinen puistotie", "5a", "B 14c"),
            ("Elisabeth Kochin tie 1", "Elisabeth Kochin tie", "1", ""),
            ("Elisabeth Kochin tie 1b D 10c", "Elisabeth Kochin tie", "1b", "D 10c"),
        ],
    )
    def test_parse_street_data_returns_correct_result(
        self, street_address, street_name, street_number, apartment
    ):
        assert (street_name, street_number, apartment) == parse_street_data(
            street_address
        )
