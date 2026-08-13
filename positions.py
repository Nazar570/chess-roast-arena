from pydantic import BaseModel


class Position(BaseModel):
    fen: str
    theme: str


POSITIONS: list[Position] = [
    Position(
        fen="r1bqkbnr/pppp1Qpp/2n5/4p3/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 0 4",
        theme="scholars_mate",
    ),
    Position(
        fen="rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 0 3",
        theme="fools_mate",
    ),
    Position(
        fen="r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P2Q/8/PPPP1PPP/RNB1K1NR b KQkq - 0 5",
        theme="hanging_queen",
    ),
    Position(
        fen="6k1/5ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1",
        theme="back_rank_mate",
    ),
    Position(
        fen="8/8/8/8/4k3/8/4P3/4K3 w - - 0 1",
        theme="hopeless_endgame",
    ),
    Position(
        fen="6rk/6pp/8/6N1/8/8/8/6K1 w - - 0 1",
        theme="smothered_mate",
    ),
    Position(
        fen="6k1/6p1/6p1/8/8/8/5PPP/q5K1 w - - 0 1",
        theme="queen_trapped",
    ),
    Position(
        fen="r1bqk2r/ppp2ppp/2n5/3np3/8/2N2N2/PPPP1PPP/R1BQ1RK1 w kq - 0 9",
        theme="pawn_storm_disaster",
    ),
    Position(
        fen="4kb1r/p2n1ppp/4q3/4p1B1/4P3/1Q6/PPP2PPP/2KR4 b - - 0 17",
        theme="opera_game_mate",
    ),
]
