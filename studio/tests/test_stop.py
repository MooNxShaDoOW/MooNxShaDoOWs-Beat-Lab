"""23 Dec (stress test on MooNxShaDoOW's PC): Stop must really stop, and the same request must work again after it."""
import threading, time, unittest

import _setup

S = _setup.studio()


class Stop(unittest.TestCase):
    def setUp(self):
        self.old = S._studio_run
        self.addCleanup(lambda: setattr(S, "_studio_run", self.old))

    def test_same_request_again_after_stop_is_made(self):
        runs = []

        def run(msg):
            runs.append(msg)
            if len(runs) == 1:
                for _ in range(500):
                    time.sleep(.01)
                    try:
                        S._stop_point()
                    except S._Cancelled:
                        return "STOPPED"
            return "SUCCESS\nmade"
        S._studio_run = run
        out = []
        t = threading.Thread(target=lambda: out.append(S._studio_sync("make a drill beat")))
        t.start()
        time.sleep(.1)
        S._JOB["id"] += 1            # what the window's Stop does
        t.join(10)
        self.assertEqual(out, ["STOPPED"])
        self.assertTrue(S._studio_sync("make a drill beat").startswith("SUCCESS"))
        self.assertEqual(len(runs), 2)

    def test_a_job_that_breaks_never_blocks_the_next(self):
        def run(msg):
            raise S._Cancelled("x")
        S._studio_run = run
        self.assertTrue(S._studio_sync("make a trap beat").startswith("STOPPED"))
        S._studio_run = lambda m: "ok"
        got = []
        t = threading.Thread(target=lambda: got.append(S._studio_sync("make a trap beat")), daemon=True)
        t.start()
        t.join(3)
        self.assertEqual(got, ["ok"])


    def test_a_failed_step_never_swallows_stop(self):
        self.assertFalse(issubclass(S._Cancelled, Exception))

    def test_the_composer_and_the_critic_notice_stop(self):
        self.assertIs(S._comp.STOP, S._stop_point)
        self.assertIs(S._cr.STOP, S._stop_point)
        import composer as C
        B = C.compose("trap", None, None, 5, "", None, 120.0, set(), prefs={}, recent=[])
        S._CUR_JOB.id = S._JOB["id"]
        S._JOB["id"] += 1
        try:
            with self.assertRaises(S._Cancelled):
                C.render(B, "/nowhere")
        finally:
            S._CUR_JOB.id = 0


if __name__ == "__main__":
    unittest.main()
