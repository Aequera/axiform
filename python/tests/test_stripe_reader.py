"""No network or Stripe credentials; fake transport only."""
import unittest
from axiform_continuity_store.stripe_reader import StripeReadError, StripeTestRefundReader


class StripeReaderTests(unittest.TestCase):
    def setUp(self):
        self.response = {'object': 'refund', 'id': 're_test123', 'livemode': False, 'status': 'succeeded',
                         'amount': 2500, 'currency': 'usd', 'charge': 'ch_test', 'payment_intent': 'pi_test'}

    def test_reads_candidate_without_network(self):
        seen = []
        result = StripeTestRefundReader(lambda refund: seen.append(refund) or self.response).get('re_test123')
        self.assertEqual(seen, ['re_test123'])
        self.assertEqual((result.status, result.amount_minor, result.currency), ('succeeded', 2500, 'usd'))

    def test_rejects_live_missing_and_wrong_identity(self):
        for changes in ({'livemode': True}, {'livemode': None}, {'id': 're_other'}, {'object': 'charge'}):
            with self.subTest(changes=changes), self.assertRaises(StripeReadError):
                StripeTestRefundReader(lambda _: {**self.response, **changes}).get('re_test123')

    def test_invalid_id_never_calls_transport(self):
        for refund_id in ('https://bad.example', '../secret', 're_x/../abc'):
            with self.subTest(refund_id=refund_id), self.assertRaises(StripeReadError):
                StripeTestRefundReader(lambda _: self.fail('transport called')).get(refund_id)

    def test_unavailable_or_malformed_stays_unknown_and_hides_errors(self):
        def failed(_):
            raise RuntimeError('private test credential')
        with self.assertRaises(StripeReadError) as caught:
            StripeTestRefundReader(failed).get('re_test123')
        self.assertNotIn('private test credential', str(caught.exception))
        for data in (None, {}, {**self.response, 'amount': True}, {**self.response, 'status': 'mystery'},
                     {**self.response, 'currency': 'USD'}, {**self.response, 'charge': {'id': 'ch_test'}}):
            with self.subTest(data=data), self.assertRaises(StripeReadError):
                StripeTestRefundReader(lambda _: data).get('re_test123')


if __name__ == '__main__':
    unittest.main()
