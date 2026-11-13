"""Official Alpaca MCP, pinned and restricted to account-reconciliation reads."""
import os
from importlib.metadata import version
from pathlib import Path

from dotenv import dotenv_values
from alpaca_mcp_server.server import build_server

READ_TOOLS = {
    'get_account_info', 'get_account_config', 'get_portfolio_history',
    'get_account_activities', 'get_account_activities_by_type',
    'get_orders', 'get_order_by_id', 'get_order_by_client_id',
    'get_all_positions', 'get_open_position', 'get_all_assets', 'get_asset',
    'get_calendar', 'get_clock', 'get_corporate_action_announcements',
    'get_corporate_action_announcement',
}


def readonly_server():
    if version('alpaca-mcp-server') != '2.4.1':
        raise RuntimeError('Review the read-only allowlist before changing Alpaca MCP version')
    os.environ['ALPACA_TOOLSETS'] = 'account,trading,assets'
    server = build_server()
    server.enable(names=READ_TOOLS, components={'tool'}, only=True)
    return server


def main():
    credentials = Path(os.environ.get('ALPACA_MCP_ENV_FILE', str(Path.home() / '.config/alpaca-mcp/credentials.env'))).expanduser()
    values = dotenv_values(credentials) if credentials.is_file() else {}
    # Load only these credentials/settings; never execute a shell dotenv file.
    for name in ('ALPACA_API_KEY', 'ALPACA_SECRET_KEY', 'ALPACA_PAPER_TRADE'):
        if values.get(name):
            os.environ[name] = values[name]
    if not all(os.environ.get(k) for k in ('ALPACA_API_KEY', 'ALPACA_SECRET_KEY')):
        raise SystemExit('Alpaca MCP needs private credentials in ~/.config/alpaca-mcp/credentials.env; see dotfiles/README.md')
    mode = os.environ.get('ALPACA_PAPER_TRADE', '').lower()
    if mode not in ('true', 'false'):
        raise SystemExit('Set ALPACA_PAPER_TRADE explicitly to true (paper) or false (live read-only)')
    readonly_server().run(transport='stdio')


if __name__ == '__main__':
    main()
