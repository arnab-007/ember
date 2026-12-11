# Oh My Zsh is installed system-wide and updated with the OS.
export ZSH=/usr/share/oh-my-zsh
export ZSH_CUSTOM="$HOME/.oh-my-zsh-custom"
DISABLE_AUTO_UPDATE=true
ZSH_CACHE_DIR="$HOME/.cache/oh-my-zsh"
mkdir -p "$ZSH_CACHE_DIR" "$ZSH_CUSTOM"

ZSH_THEME="agnoster"
plugins=(git sudo colored-man-pages command-not-found extract history-substring-search)

source "$ZSH/oh-my-zsh.sh"

# Debian packages: suggestions as you type, coloured commands
source /usr/share/zsh-autosuggestions/zsh-autosuggestions.zsh
source /usr/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh

# fuzzy history (Ctrl+R) and file search (Ctrl+T)
[ -f /usr/share/doc/fzf/examples/key-bindings.zsh ] && source /usr/share/doc/fzf/examples/key-bindings.zsh

# friendlier defaults
alias ls='eza --group-directories-first --icons=auto'
alias ll='eza -l --group-directories-first --git --icons=auto'
alias la='eza -la --group-directories-first --git --icons=auto'
alias cat='batcat --paging=never --style=plain'
HISTSIZE=50000
SAVEHIST=50000
setopt hist_ignore_dups share_history

# hide user@host in the prompt on your own machine
DEFAULT_USER="$USER"
