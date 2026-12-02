#!/usr/bin/env perl
# check-output.pl: deterministic last line of defense before anything reaches out/ or portfolio/.
#
# Fails (exit 1) when a checked file contains:
#   - a sensitive term from a project's redact.txt, work/pseudonyms.tsv (left column)
#     or project.local.yaml (client_real_name), matched case-insensitively and ignoring accents
#   - an em dash
#   - a banned word from banned-words.txt (only when the output language is English)
#   - more words than the cap (frontmatter, Mermaid blocks and HTML comments excluded)
#
# Usage:
#   check-output.pl [--project DIR]... [--max-words N] [--lang CODE] [--config FILE] FILE...
#   check-output.pl --count FILE...        # print word counts only
# Exit codes: 0 pass, 1 fail, 2 usage error.
#
# Reads only the files it is given. No network, no writes. Needs perl core modules only.
use strict;
use warnings;
use utf8;
use Getopt::Long qw(GetOptions);
use File::Basename qw(dirname);
use Unicode::Normalize qw(NFD);

binmode STDOUT, ':encoding(UTF-8)';
binmode STDERR, ':encoding(UTF-8)';

my (@projects, $max_words, $lang, $config, $count_only);
GetOptions(
    'project=s'   => \@projects,
    'max-words=i' => \$max_words,
    'lang=s'      => \$lang,
    'config=s'    => \$config,
    'count'       => \$count_only,
) or usage();
my @files = @ARGV;
usage() unless @files;

sub usage {
    print STDERR "usage: check-output.pl [--project DIR]... [--max-words N] [--lang CODE] [--config FILE] FILE...\n";
    print STDERR "       check-output.pl --count FILE...\n";
    exit 2;
}

sub slurp {
    my ($path) = @_;
    open my $fh, '<:encoding(UTF-8)', $path or die "cannot read $path: $!\n";
    local $/;
    my $text = <$fh>;
    close $fh;
    return $text;
}

# Lowercase, strip accents, collapse whitespace: "Società  Rossi" and "societa rossi" compare equal.
sub norm {
    my ($s) = @_;
    $s = NFD($s);
    $s =~ s/\p{Mn}//g;
    $s = lc $s;
    $s =~ s/\s+/ /g;
    return $s;
}
# Words that count toward the cap: tokens with at least one letter or digit,
# outside the YAML frontmatter, Mermaid code blocks and HTML comments.
sub count_words {
    my ($text) = @_;
    $text =~ s/\A\x{FEFF}?---[ \t]*\r?\n.*?^---[ \t]*\r?$//ms;
    $text =~ s/^```mermaid[^\n]*\n.*?^```[ \t]*$//msg;
    $text =~ s/<!--.*?-->//sg;
    my $n = 0;
    $n++ for grep { /[\p{L}\p{N}]/ } split /\s+/, $text;
    return $n;
}

if ($count_only) {
    printf "%d\t%s\n", count_words(slurp($_)), $_ for @files;
    exit 0;
}

# Defaults come from fde-journal.yaml when present (flat keys only), then from the flags.
$config //= 'fde-journal.yaml' if -f 'fde-journal.yaml';
my %cfg = (output_language => 'en', max_words => 1200);
if (defined $config) {
    for my $line (split /\n/, slurp($config)) {
        next if $line =~ /^\s/;    # nested keys are not needed here
        $cfg{$1} = $2 if $line =~ /^(output_language|max_words):\s*"?([^"#\s]+)"?/;
    }
}
$lang      //= $cfg{output_language};
$max_words //= $cfg{max_words};

# Collect sensitive terms from every project directory given.
my %terms;    # normalized term => original spelling
my $short = 0;
sub add_term {
    my ($t) = @_;
    $t =~ s/^\s+|\s+$//g;
    return if $t eq '';
    my $n = norm($t);
    if (length($n) < 2) { $short++; return }
    $terms{$n} //= $t;
}
for my $dir (@projects) {
    $dir =~ s{/+$}{};
    die "project directory not found: $dir\n" unless -d $dir;
    if (-f "$dir/redact.txt") {
        for (split /\r?\n/, slurp("$dir/redact.txt")) {
            next if /^\s*(#|$)/;
            add_term($_);
        }
    }
    if (-f "$dir/work/pseudonyms.tsv") {
        for (split /\r?\n/, slurp("$dir/work/pseudonyms.tsv")) {
            next if /^\s*(#|$)/;
            my ($real) = split /\t/, $_, 2;
            add_term($real);
        }
    }
    if (-f "$dir/project.local.yaml") {
        for (split /\r?\n/, slurp("$dir/project.local.yaml")) {
            add_term($1) if /^client_real_name:\s*"?([^"#]+?)"?\s*(#.*)?$/;
        }
    }
}
print STDERR "WARNING: ignored $short term(s) shorter than 2 characters\n" if $short;
if (@projects && !%terms) {
    print STDERR "FAIL: no sensitive terms found in the given projects, nothing to check against\n";
    exit 1;
}

my @banned;
if ($lang eq 'en') {
    my $list = dirname(__FILE__) . '/banned-words.txt';
    die "missing $list\n" unless -f $list;
    for (split /\r?\n/, slurp($list)) {
        next if /^\s*(#|$)/;
        push @banned, norm($_);
    }
}

my $fail = 0;
my $total_words = 0;
for my $file (@files) {
    my $text  = slurp($file);
    my @lines = split /\n/, $text, -1;
    my @nlines = map { norm($_) } @lines;
    my $whole = norm($text);

    for my $n (sort keys %terms) {
        next if index($whole, $n) < 0;
        my ($ln) = grep { index($nlines[$_], $n) >= 0 } 0 .. $#nlines;
        my $where = defined $ln ? "$file:" . ($ln + 1) : "$file (spans lines)";
        print "FAIL sensitive term \"$terms{$n}\" in $where\n";
        $fail = 1;
    }
    for my $i (0 .. $#lines) {
        if ($lines[$i] =~ /\x{2014}/) {
            print "FAIL em dash in $file:" . ($i + 1) . "\n";
            $fail = 1;
        }
        for my $w (@banned) {
            if ($nlines[$i] =~ /(?<![\p{L}\p{N}-])\Q$w\E(?![\p{L}\p{N}-])/) {
                print "FAIL banned word \"$w\" in $file:" . ($i + 1) . "\n";
                $fail = 1;
            }
        }
    }
    my $words = count_words($text);
    $total_words += $words;
    if ($words > $max_words) {
        print "FAIL $file has $words words (max $max_words, frontmatter and Mermaid excluded)\n";
        $fail = 1;
    }
}

if ($fail) {
    print STDERR "FAIL: see the findings above\n";
    exit 1;
}
printf "PASS: %d file(s) clean against %d term(s), %d word(s)%s\n",
    scalar @files, scalar keys %terms, $total_words,
    ($lang eq 'en' ? '' : ", banned-word check skipped for language '$lang'");
exit 0;
