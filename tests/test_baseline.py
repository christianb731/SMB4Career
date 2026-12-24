from pathlib import Path
import sqlite3
import tempfile
import unittest
from uuid import UUID

from src.baseline import roster
from src import preflight


class RosterTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)
        self.cfg=preflight.load(preflight.ROOT/"config/diagnostics.json")
        key=UUID(int=100)
        self.file=self.folder/f"league-{key}.sqlite"
        self.db=sqlite3.connect(self.file)
        self.addCleanup(self.db.close)
        self.db.executescript("""
        CREATE TABLE t_leagues(GUID,name);
        CREATE TABLE t_baseball_players(GUID,teamGUID);
        CREATE TABLE v_baseball_player_info(baseballPlayerGUID,firstName,lastName);
        CREATE TABLE t_teams(GUID,teamName);
        CREATE TABLE t_lineups(GUID,teamGUID);
        CREATE TABLE t_starting_lineups(startingLineupID,lineupGUID,usesDesignatedHitter);
        CREATE TABLE t_batting_orders(startingLineupID,battingOrder,baseballPlayerGUID);
        CREATE TABLE t_defensive_positions(startingLineupID,defensivePosition,baseballPlayerGUID);
        CREATE TABLE t_pitching_rotations(lineupGUID,pitchingRotation,pitcherGUID);
        """)
        sql=self.db.execute
        sql("INSERT INTO t_leagues VALUES(?,?)",(key.bytes,self.cfg["settings"]["league"]))
        for i,name in enumerate(self.cfg["teams"].values(),1):
            sql("INSERT INTO t_teams VALUES(?,?)",(i,name))
            sql("INSERT INTO t_lineups VALUES(?,?)",(i,i))
            sql("INSERT INTO t_starting_lineups VALUES(?,?,1)",(i,i))
            for slot in range(1,14):
                guid=UUID(int=i*100+slot).bytes
                sql("INSERT INTO t_baseball_players VALUES(?,?)",(guid,i))
                sql("INSERT INTO v_baseball_player_info VALUES(?,'Same','Name')",(guid,))
                if slot<=8:
                    sql("INSERT INTO t_defensive_positions VALUES(?,?,?)",(i,slot,guid))
                if slot<=9:
                    sql("INSERT INTO t_batting_orders VALUES(?,?,?)",(i,slot,guid))
                else:
                    sql("INSERT INTO t_pitching_rotations VALUES(?,?,?)",(i,slot-9,guid))
        self.db.commit()

    def test_distinct_keys_even_when_names_collide(self):
        before=preflight.digest(self.file)
        card=roster(self.folder,self.cfg)
        self.assertEqual(before,preflight.digest(self.file))
        lineup=card["teams"]["away"]["batting"]
        self.assertNotEqual(lineup[1]["guid"],lineup[2]["guid"])

    def test_cross_team(self):
        self.db.execute("UPDATE t_baseball_players SET teamGUID=2")
        self.db.commit()
        with self.assertRaisesRegex(ValueError,"unrostered"):
            roster(self.folder,self.cfg)

    def test_zero(self):
        self.db.execute("UPDATE t_baseball_players SET GUID=zeroblob(16) WHERE rowid=1")
        self.db.commit()
        with self.assertRaisesRegex(ValueError,"malformed"):
            roster(self.folder,self.cfg)
