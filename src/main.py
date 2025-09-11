from bot.tera_bot import TeraBot


def main() -> None:
    """
    Entry point of the trading bot.

    Initializes the TeraBot instance and starts its execution loop.
    """
    terabot: TeraBot = TeraBot()
    terabot.run()


if __name__ == "__main__":
    main()
