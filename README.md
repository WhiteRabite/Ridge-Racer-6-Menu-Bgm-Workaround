# RR6 Recomp — MenuBgmFix

MuteWorx | v0.0.2-preview | Windows
<img width="4096" height="2160" alt="image" src="https://github.com/user-attachments/assets/37a7ab8f-b8be-4913-abcc-4abfe2b5d24b" />

Community experiment to restore full-length Find Your Way in World Xplorer. The original local fix was reported working by its developer; this portable source release has not been tested in-game. Not affiliated with Namco or the recomp project.

## Launch an existing working patch
Run `Play_RR6_Full_Track_Fixed.cmd` and enter the installation directory (containing `bin/rr6_recomp.exe`) and the existing patched game-data directory (containing `default.xex` and `RRM.DAT`). Always use that data directory to retain the fix. The launcher does not create patched data or modify your installation.

## Experimental compact builder
Requires Python 3, your own lawfully obtained game data, stereo 44.1 kHz PCM WAV of the full track (~7:27.5), and a separately obtained authorized copy of Microsoft's XMA encoder. The original compact script used a staged archive from the expanded-bank experiment; a stock archive may not be compatible. The exact expanded-bank construction procedure is not included in the recovered source. Only the original cue size and offset are checked, not a complete supported-build fingerprint. Do not assume other revisions are supported.

Close the game. Copy your entire compatible game-data directory to a separate test directory. From a terminal run:

```bat
python Build_RR6_Compact.py --archive "C:\path\to\compatible\RRM.DAT" --wav "C:\path\to\Find_Your_Way.wav" --encoder "C:\path\to\xmaencode.exe" --output "C:\path\to\RRM.patched.DAT"
```

The output must not already exist. Keep the original archive. In the separate test directory only, rename its RRM.DAT to RRM.original.DAT and copy the new output into that directory as RRM.DAT. Run the launcher and select this directory. Test menu playback beyond the original cutoff, then close and reopen the game and repeat. The build checks encoded duration and readback, not actual game playback.

## Uninstall
Launch the original installation with its original data directory, or restore RRM.original.DAT in the separate test directory. No original game files are distributed.

## Scope
This preview contains the portable launcher and recovered compact patch algorithm only. The generic mod loader is redundant; the missing one-shot launcher is replaced by explicit instructions. Debugger-based verification code and local logs are intentionally excluded. This is not a self-contained one-click patch for stock game data. License for the original scripts is not yet selected by their owner.
