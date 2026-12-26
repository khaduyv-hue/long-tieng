// Nhân vật cuộc sống: chân dung nét mực run tay, 4 chỉ số Não / Self / Work / Child. Mỗi đoạn vòng = 1 ngày đã tích trong 7 ngày gần nhất (tối đa 5 vạch).
const PAPER = "#F8F7F4", INK = "#141416", SEAL = "#B3261E", GRAY = "#6B6A66";   // luôn giữ giao diện sáng
const AREAS = [
  { n: "Não", q: "Học ít nhất 30 phút?", icon: "brain" },
  { n: "Self", q: "Vì mình nhiều hơn?", icon: "heart" },
  { n: "Work", q: "Xong việc chính?", icon: "hand" },
  { n: "Child", q: "Làm việc mình thích?", icon: "smiley" },
];
// Chân dung nét cọ: mỗi lớp là [nhóm, màu, các đa giác "x y x y|..."], đơn vị 1/4 trên khung 200 x 248
const PORT = {"L":[["n","P","356 496 444 496 452 648 440 655 420 663 408 666 396 666 384 664 372 661 360 655 348 648 356 496"],["n","S","356 528 368 541 380 551 392 556 403 558 415 555 423 551 434 541 444 528 444 556 428 571 415 578 402 581 391 580 384 578 369 571 354 560 356 528"],["n","K","357 504 359 524 359 543 352 621 349 640 347 640 346 620 347 562 350 523 355 504|445 504 450 523 451 543 454 620 453 640 451 640 448 621 443 563 441 524 443 504"],["b","K","56 992 60 950 68 912 77 877 91 841 108 808 127 779 148 753 175 727 207 703 244 680 287 659 336 640 354 654 368 662 386 669 400 670 418 668 432 662 450 652 464 640 498 652 530 665 558 678 582 691 604 706 626 723 646 742 662 761 680 785 693 808 705 833 716 861 726 891 734 924 740 960 744 992 56 992"],["b","G","336 640 354 654 368 662 382 668 396 670 414 669 432 662 450 652 464 640 476 648 456 666 435 679 415 686 395 688 381 686 368 681 354 674 341 664 324 648 336 640|120 920 125 903 131 886 148 853 157 838 179 809 191 795 218 771 232 760 206 785 194 798 173 827 154 857 120 920|160 960 171 928 178 912 195 883 204 868 226 842 238 830 250 818 264 808 239 831 228 844 208 871 191 900 160 960|232 976 234 963 242 938 248 926 260 904 276 883 284 873 304 856 287 875 279 885 265 906 248 941 232 976|512 736 541 743 569 755 583 762 607 780 619 790 639 812 648 824 628 802 616 792 593 774 567 760 512 736"],["h","P","272 352 276 436 269 435 262 433 257 430 250 423 242 408 240 391 241 374 245 366 248 361 254 355 260 353 265 352 272 352|528 352 535 352 540 353 546 355 552 361 555 366 559 374 560 391 558 408 550 423 543 430 538 433 531 435 524 436 528 352"],["h","K","272 353 258 357 252 362 248 368 246 375 244 382 245 398 246 405 252 419 257 424 263 429 273 432 271 419 270 360 271 352 273 352 275 360 280 426 279 437 268 439 259 436 251 431 245 424 241 416 236 399 235 390 236 381 237 373 241 364 247 357 254 351 263 348 272 351|528 351 537 348 546 351 553 357 559 364 562 373 565 390 564 399 559 416 555 424 549 431 541 436 532 439 521 437 521 418 525 360 527 352 529 352 530 360 529 427 527 432 537 429 543 425 548 419 554 405 556 390 554 375 548 362 543 357 528 353"],["h","P","264 352 265 337 268 320 273 307 280 293 288 282 299 271 311 261 325 253 340 246 358 240 375 237 395 235 415 236 432 238 451 243 466 248 481 256 492 263 510 280 518 290 524 301 530 313 533 326 536 352 535 372 533 397 525 434 514 464 500 490 485 510 467 527 447 541 425 550 400 556 383 553 364 546 342 534 324 519 307 501 292 475 281 451 271 420 266 387 264 352"],["h","K","265 344 273 400 279 427 288 453 300 478 307 489 324 511 334 520 345 528 368 542 394 549 406 549 432 542 456 529 477 512 494 490 508 466 522 427 528 400 535 344 537 344 539 358 538 373 535 401 530 429 521 457 516 470 501 495 493 507 484 518 462 538 436 552 408 561 392 561 378 557 364 552 338 538 326 529 316 519 306 508 297 496 290 484 278 457 266 415 261 373 261 358 263 344|248 384 242 350 240 313 243 285 250 255 261 229 268 216 277 204 295 186 319 170 331 163 348 157 361 153 379 150 393 149 411 149 452 155 467 159 482 164 504 177 516 186 526 196 541 218 549 235 554 251 558 268 560 286 561 310 560 331 557 353 552 376 548 355 543 335 536 318 530 306 519 292 507 279 492 268 480 260 457 271 429 278 401 281 334 284 313 287 296 292 284 306 273 324 263 345 248 384"],["h","G","288 248 297 236 307 225 331 207 345 200 373 190 387 187 417 184 432 184 403 187 388 190 361 200 347 206 322 221 288 248|312 264 324 253 336 244 350 236 379 223 394 219 425 213 456 211 472 212 426 217 396 224 381 229 353 241 312 264|464 232 482 237 491 242 506 254 512 262 522 278 529 295 532 304 519 280 507 265 487 247 464 232"],["h","K","316 340 324 338 333 338 366 337 375 339 384 344 389 353 391 362 391 379 390 388 388 398 380 405 371 408 320 409 311 408 302 405 295 398 292 388 292 363 293 353 298 344 306 339 316 341 316 343 304 350 301 356 301 387 302 393 306 398 313 399 369 399 376 397 380 393 381 387 381 356 378 350 373 347 324 346 316 344|436 340 444 338 453 338 486 337 495 339 504 344 510 353 511 371 510 388 507 397 500 405 491 408 457 409 431 408 422 405 415 398 412 388 412 363 413 353 418 344 426 339 436 341 436 343 424 350 421 356 420 387 422 393 426 398 433 400 489 399 496 397 499 393 501 387 502 363 500 356 498 350 493 347 444 346 436 344|385 359 390 354 397 352 411 354 416 359 416 361 404 360 386 361|296 357 285 357 275 354 266 349 266 347 277 347 287 349 296 355|506 355 514 350 524 347 534 347 534 349 526 354 516 357 506 357|296 323 301 316 308 312 316 309 332 305 357 306 373 311 380 315 380 317 356 315 341 316 305 324 296 325|420 315 426 310 434 306 442 304 459 304 476 307 484 310 498 317 504 323 504 325 474 317 459 316 429 318 420 317|406 388 406 404 397 435 397 442 398 448 403 451 410 452 418 451 418 452 411 456 402 456 394 452 390 443 390 434 396 410 406 388|354 374 352 381 347 385 341 385 336 381 334 374 336 367 341 363 347 363 352 367|470 374 468 381 463 385 457 385 452 381 450 374 452 367 457 363 463 363 468 367"]],"P":[[["a","K","504 968 468 786 457 722 452 676 452 667 454 659 458 652 465 644 472 639 484 634 502 631 512 632 564 648 596 738 680 968 504 968"],["a","G","504 992 491 936 479 880 454 750 448 712 471 804 487 879 498 935 503 973 504 992"],["a","P","420 600 419 590 420 577 423 566 429 557 434 552 444 546 456 542 469 540 483 540 497 542 505 544 515 550 523 559 530 568 534 580 536 592 536 606 533 619 530 627 525 633 519 638 509 644 496 649 483 650 469 650 456 648 444 644 434 638 428 632 420 600"],["a","K","419 600 415 590 415 578 418 567 424 557 432 549 441 542 452 538 463 536 485 535 496 537 507 540 517 546 526 554 532 563 536 574 539 585 540 596 538 618 534 629 526 638 517 645 507 650 485 654 463 654 452 651 442 647 432 641 424 632 419 611 419 600 421 600 426 609 431 629 437 635 445 640 455 644 465 646 475 647 495 645 504 642 513 638 521 632 527 625 531 606 531 596 528 577 524 568 518 560 512 553 503 549 494 546 484 544 464 545 445 550 437 555 430 562 426 570 423 580 421 600"],["a","P","468 544 492 452 499 448 507 449 511 455 512 460 506 512 504 544 468 544"],["a","K","467 544 466 536 475 496 487 455 491 447 500 443 509 446 515 453 516 462 510 511 508 539 505 547 475 547 468 545 468 543 475 541 501 541 501 517 507 462 507 457 505 453 501 453 497 454 495 458 473 538 469 544|444 584 454 579 464 577 475 577 496 578 516 584 485 583 444 584|440 612 463 609 486 611 520 616 508 617 463 616 451 615 440 612"]],[["a","K","584 992 591 919 597 846 599 783 600 712 564 488 640 472 712 712 726 861 734 927 744 992 584 992"],["a","G","564 488 584 588 600 688 604 722 602 790 599 857 593 925 584 992 594 857 596 790 596 722 592 689 572 555 564 488"],["a","P","552 456 548 441 547 424 552 409 561 398 567 394 573 392 580 391 588 391 600 395 606 399 612 404 616 410 619 417 622 429 622 437 618 455 608 472 552 456"],["a","K","551 456 546 450 544 443 543 428 544 420 549 405 560 393 567 389 583 386 591 387 598 389 605 393 612 398 617 403 624 418 626 433 624 448 622 456 615 469 608 475 558 461 552 457 552 455 560 455 606 468 614 453 617 440 617 427 616 420 610 409 606 404 595 398 589 396 577 396 571 398 561 405 554 416 551 428 553 456"],["a","P","552 416 535 390 530 378 528 370 527 361 528 352 531 349 537 346 544 346 547 348 552 354 572 408 552 416"],["a","K","551 417 546 414 537 401 529 387 525 377 523 366 523 355 525 348 530 343 537 341 544 341 550 344 554 349 557 354 574 403 574 410 558 417 552 417 552 415 555 411 568 406 547 354 541 350 538 350 535 351 533 353 532 356 533 370 539 388 552 410 553 415|564 440 570 436 576 433 583 433 596 434 608 440 589 439 571 441 564 440"]],[["a","K","760 992 640 992 638 960 634 942 631 929 625 916 619 903 610 891 600 880 404 800 401 784 402 766 408 748 415 736 424 725 432 720 656 792 674 800 689 810 704 823 716 838 727 855 738 879 746 902 752 927 756 955 760 992"],["a","G","432 720 523 745 644 784 674 796 700 815 721 840 736 868 747 898 754 929 758 960 760 992 750 930 743 899 731 870 716 843 696 820 670 802 641 791 521 752 461 732 432 720|404 800 446 814 529 847 591 873 609 886 622 905 632 926 638 947 640 970 640 992 634 948 628 927 618 908 605 890 588 878 485 837 424 810 404 800"],["a","P","424 716 408 800 394 807 381 810 367 811 352 809 336 804 326 805 317 803 309 798 305 792 303 784 304 780 295 777 292 774 288 769 286 762 288 756 292 750 296 748 290 744 287 739 287 733 289 726 294 720 301 714 320 705 342 699 356 698 370 699 385 701 399 704 412 709 424 716"],["a","K","423 717 389 706 366 703 354 703 331 706 320 709 300 720 293 728 291 737 299 747 293 756 291 765 297 773 307 779 309 791 316 798 327 800 339 801 362 807 374 807 385 806 396 802 405 798 418 727 423 716 425 716 425 729 411 802 399 810 387 814 374 815 361 815 349 813 337 809 325 809 312 805 302 795 300 784 291 779 283 768 284 753 290 747 283 739 285 724 294 713 305 706 317 701 341 695 366 694 391 698 415 707 425 715|296 748 305 744 314 743 324 743 342 746 360 752 305 750 296 748|304 780 312 777 320 775 328 775 344 777 360 782 312 782 304 780|368 696 355 720 353 726 352 740 349 733 348 726 349 718 356 705 361 699 368 696"]],[["a","K","560 992 564 941 566 882 562 675 564 637 568 600 656 600 676 736 692 827 712 911 723 952 736 992 560 992"],["a","G","568 600 566 678 568 809 568 888 566 940 564 966 560 992 562 940 563 887 558 704 560 652 563 626 568 600"],["a","P","552 488 554 478 560 468 570 460 584 455 598 452 617 453 634 458 646 465 653 475 655 481 656 488 656 560 655 566 651 574 644 580 635 585 624 588 608 590 592 589 580 587 570 583 561 578 555 571 552 563 552 488"],["a","K","551 488 551 475 558 464 569 456 580 451 593 448 605 448 618 448 630 452 642 457 652 465 659 477 661 490 660 563 655 575 645 584 634 590 621 593 609 594 597 594 584 592 572 589 561 582 552 573 548 560 549 500 551 488 553 488 555 500 556 559 558 569 566 576 575 581 597 586 609 586 631 581 640 577 648 570 651 561 651 491 650 480 645 471 637 465 627 460 605 456 594 457 583 459 572 463 564 469 558 478 553 488"],["a","P","584 456 581 442 580 424 580 413 582 399 586 389 592 382 598 379 605 379 611 382 616 386 619 393 622 401 623 425 620 460 584 456"],["a","K","583 456 579 451 576 432 575 413 578 400 579 393 586 381 592 377 600 374 608 375 614 379 620 384 625 397 626 403 628 422 625 454 623 462 614 463 590 460 584 457 584 455 591 453 617 457 619 422 617 399 612 389 609 386 601 383 597 385 590 392 588 397 585 408 584 431 586 449 585 456|556 512 564 509 572 508 596 508 612 510 604 512 572 515 564 514 556 512|556 540 572 536 588 536 612 538 604 540 572 543 564 542 556 540|560 568 567 565 575 563 597 563 612 564 605 566 583 569 568 570 560 568"]],[["a","K","592 992 597 897 615 605 618 521 616 448 708 448 716 582 727 722 742 862 760 992 592 992"],["a","G","616 448 620 484 621 521 621 557 618 630 592 992 594 919 613 557 616 448"],["a","P","640 320 612 220 612 216 614 210 616 208 622 206 632 208 638 212 640 216 668 312 640 320"],["a","K","639 320 634 313 608 222 607 213 614 204 624 201 633 203 641 210 647 226 669 301 671 311 664 317 648 321 640 321 640 319 647 315 664 309 637 221 634 215 630 212 624 210 619 212 616 215 617 221 641 311 641 320"],["a","P","672 312 692 212 693 208 698 204 701 203 707 202 712 205 714 208 716 215 700 320 672 312"],["a","K","671 312 670 304 688 211 693 202 702 198 712 200 719 208 721 217 703 320 694 322 679 317 672 313 672 311 680 311 698 315 712 217 711 212 708 208 703 207 699 209 696 214 677 305 673 312"],["a","P","616 384 612 361 613 342 619 326 623 319 631 312 637 307 647 303 657 300 668 300 676 301 686 305 692 309 700 316 708 330 712 342 714 356 713 372 710 393 706 404 701 414 692 423 681 429 669 432 656 431 644 427 634 419 627 411 620 397 616 384"],["a","K","615 384 610 374 608 363 608 352 609 341 612 330 618 320 625 311 634 304 645 299 656 296 668 296 679 297 690 302 700 309 707 318 712 328 716 339 718 361 716 383 711 405 705 415 697 424 688 431 677 434 665 436 654 435 643 430 634 424 626 415 620 406 615 395 615 384 617 384 626 403 632 411 638 418 647 423 656 427 665 428 675 427 684 423 692 417 698 410 703 402 708 382 709 361 707 341 704 332 699 323 693 316 686 310 677 306 667 305 657 305 648 307 639 311 631 317 625 324 620 333 617 343 616 353 617 384|628 360 636 354 645 351 655 350 665 352 674 355 682 361 688 368 672 360 663 357 655 357 628 360"]]],"mf":"368 495 375 493 387 492 411 493 429 491 436 491 436 493 431 496 418 500 399 503 380 503 374 501 368 497","ms":"360 487 368 489 393 497 406 497 419 494 431 489 444 482 444 482 440 489 429 498 415 505 400 508 392 508 377 503 364 495 360 489","ex":[["h","S2","486 473 489 473 488 485|486 483 489 483 488 494|481 490 483 490 483 501|463 490 466 490 465 501|474 499 477 499 476 510|468 495 471 495 470 506|456 502 458 502 458 513|451 512 454 512 453 524|439 509 442 509 441 520|436 528 439 528 438 539|434 514 436 514 436 525|427 516 429 516 429 527|418 517 421 517 421 528|409 536 412 536 412 547|404 521 406 521 406 532|397 537 400 537 399 548|390 539 393 539 393 550|383 531 386 531 385 542|378 535 380 535 380 546|368 533 371 533 370 545|359 516 362 516 361 527|358 510 360 510 360 521|354 504 357 504 357 515|347 511 350 511 349 522|346 507 349 507 348 519|336 496 339 496 338 507|323 493 325 493 325 504|327 487 330 487 329 498|315 475 318 475 318 486|306 469 309 469 308 480"],["b","G","400 736 402 779 402 845 404 888 398 845 396 801 397 758 400 736|176 776 213 797 251 816 271 823 291 829 312 833 333 834 354 833 375 830 396 824 376 832 355 837 333 839 312 838 290 835 269 829 249 822 229 813 210 802 193 790 176 776|624 776 607 790 590 802 571 813 551 822 531 829 510 835 488 838 467 839 445 837 424 832 404 824 425 830 446 833 467 834 488 833 509 829 529 823 549 816 587 797 624 776"]]};
const LV_STEP = 8, TIERS = [1, 10, 20, 30];   // cứ 8 lần tích lên 1 cấp; cấp 10, 20, 30 đổi hẳn dáng: càng cao càng to con
const PW = 200, PH = 248, DAY = 86400000;
const dayAt = (y, m, d) => Date.UTC(y, m - 1, d) / DAY;
const FORMATS = new Map(), formatOf = (locale, options) => { const key = locale + JSON.stringify(options); if (!FORMATS.has(key)) FORMATS.set(key, new Intl.DateTimeFormat(locale, options)); return FORMATS.get(key); };
const dayOf = (when, zone) => {
  if (typeof when === "number" && Math.abs(when) < 1e7) return when;
  const date = new Date(when ?? NaN), p = {};
  if (isNaN(date)) return NaN;
  for (const { type, value } of formatOf("en-US", { timeZone: zone, year: "numeric", month: "numeric", day: "numeric" }).formatToParts(date)) p[type] = +value;
  return dayAt(p.year, p.month, p.day);
};
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: INK, lineLimit: 1, ...o });

const todayOf = ctx => dayOf(ctx.now, ctx.timeZone);
const logOf = (ctx, i) => (ctx.state.log ?? [[], [], [], []])[i] ?? [];
// Não, Self và Work tích được nhiều lần mỗi ngày, tối đa CAP. Self: cứ 2 lần trong 7 ngày là 1 vạch; Não, Work: mỗi lần là 1 vạch (ngày thường không bị tụt, làm thêm thì được thưởng). Child: mỗi ngày 1 lần.
const CAP = 5, MULTI = { 0: { key: "nao", perBar: 1 }, 1: { key: "tim", perBar: 2 }, 2: { key: "tay", perBar: 1 } };
const countsOf = (ctx, i) => ctx.state[MULTI[i].key] ?? Object.fromEntries(logOf(ctx, i).map(d => [d, 1]));
const cntOf = (ctx, i) => (MULTI[i] ? countsOf(ctx, i)[todayOf(ctx)] ?? 0 : logOf(ctx, i).includes(todayOf(ctx)) ? 1 : 0);
const barsOf = (ctx, i) => {
  const td = todayOf(ctx);
  if (MULTI[i]) return Math.min(5, Math.floor(Object.entries(countsOf(ctx, i)).filter(([d]) => +d <= td && +d > td - 7).reduce((n, [, c]) => n + c, 0) / MULTI[i].perBar));
  return Math.min(5, logOf(ctx, i).filter(d => d <= td && d > td - 7).length);
};
const doneOf = (ctx, i) => cntOf(ctx, i) > 0;
const setCnt = (ctx, i, c) => {   // ghi số lần hôm nay của Self hoặc Work, giữ log[i] (các ngày có tích) cho đồng bộ
  const td = todayOf(ctx), map = { ...countsOf(ctx, i) }, log = (ctx.state.log ??= [[], [], [], []]);
  ctx.state[MULTI[i].key] = map;
  if (c > 0) map[td] = c; else delete map[td];
  for (const k of Object.keys(map)) if (+k < td - 14) delete map[k];
  log[i] = Object.keys(map).map(Number).sort((a, b) => a - b);
};
const xpOf = ctx => ctx.state.xp ?? (ctx.state.log ?? []).reduce((n, l) => n + l.length, 0);
const info = ctx => {
  const b = AREAS.map((_, i) => barsOf(ctx, i)), sum = b.reduce((x, y) => x + y, 0), lo = Math.min(...b);
  const weak = lo <= 2 && b.filter(v => v === lo).length === 1 ? b.indexOf(lo) : -1;   // chỉ báo đỏ khi đúng một chỉ số thấp nhất; bằng nhau thì không báo ai
  const done = AREAS.map((_, i) => doneOf(ctx, i)), cnt = AREAS.map((_, i) => cntOf(ctx, i));
  const next = done.indexOf(false) < 0 ? -1 : weak >= 0 && !done[weak] ? weak : done.indexOf(false);
  const pose = done[ctx.state.last ?? -1] ? ctx.state.last : -1;   // dáng theo mục vừa tích: Não chạm thái dương, Self đặt tay lên ngực, Work giơ ngón cái, Child giơ chữ V
  const xp = xpOf(ctx), level = 1 + Math.floor(xp / LV_STEP), tier = TIERS.filter(v => level >= v).length - 1;
  return { pose, xp, level, tier, cnt, b, sum, weak, done, next, left: done.filter(x => !x).length };
};
// ---- Bộ nét cọ dùng chung: mọi hình vẽ là đa giác tính từ điểm, đơn vị pt trong khung w x h
const rng = s => { let a = (s * 2654435761) >>> 0 || 1; return () => { a = (a + 0x6D2B79F5) >>> 0; let x = Math.imul(a ^ (a >>> 15), 1 | a); x ^= x + Math.imul(x ^ (x >>> 7), 61 | x); return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; };
const u01 = v => Math.round(Math.min(1, Math.max(0, v)) * 1000) / 1000;
const poly = (p, w, h) => [...p.map(([x, y], i) => [i ? "L" : "M", u01(x / w), u01(y / h)]), ["Z"]];
const resample = (p, n) => { const L = [0]; for (let i = 1; i < p.length; i++) L.push(L[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); let j = 0;
  return Array.from({ length: n }, (_, i) => { const s = L[L.length - 1] * i / (n - 1); while (j < L.length - 2 && L[j + 1] < s) j++; const q = (s - L[j]) / (L[j + 1] - L[j] || 1); return [p[j][0] + (p[j + 1][0] - p[j][0]) * q, p[j][1] + (p[j + 1][1] - p[j][1]) * q]; }); };
const soft = p => { for (let k = 0; k < 2; k++) p = [p[0], ...p.slice(1).flatMap((q, i) => [0.25, 0.75].map(f => [p[i][0] + (q[0] - p[i][0]) * f, p[i][1] + (q[1] - p[i][1]) * f])), p[p.length - 1]]; return p; };   // bo tròn góc
// nét cọ: a, b = bề rộng ở đầu và đuôi (so với chỗ đậm nhất tại peak), rough = độ xơ mép
const brush = (pts, W, { seed = 1, a = 0.7, b = 0.3, rough = 0.06, n = 12, peak = 0.35 } = {}) => { const r = rng(seed), p = resample(pts, n), A = [], B = [];
  p.forEach(([x, y], i) => { const t = i / (n - 1), [x0, y0] = p[Math.max(0, i - 1)], [x1, y1] = p[Math.min(n - 1, i + 1)], L = Math.hypot(x1 - x0, y1 - y0) || 1, nx = -(y1 - y0) / L, ny = (x1 - x0) / L;
    const k = (t < peak ? a + (1 - a) * Math.sin(t / peak * Math.PI / 2) : b + (1 - b) * Math.cos((t - peak) / (1 - peak) * Math.PI / 2)) * (i === 0 || i === n - 1 ? 0.45 : 1) * W / 2, h1 = k * (1 + rough * (2 * r() - 1)), h2 = k * (1 + rough * (2 * r() - 1));
    A.push([x + nx * h1, y + ny * h1]); B.push([x - nx * h2, y - ny * h2]); }); return [...A, ...B.reverse()]; };
const blob = (cx, cy, R, seed, n = 30) => { const r = rng(seed), hs = [2, 3, 4, 5, 6].map(k => [k, (0.006 + 0.026 * r()) / k ** 0.35, r() * 6.3]); return Array.from({ length: n }, (_, i) => { const a = i * 2 * Math.PI / n, q = R * (1 + hs.reduce((s, [k, m, f]) => s + m * Math.sin(k * a + f), 0)); return [cx + q * Math.cos(a), cy + q * Math.sin(a)]; }); };
const Ink = (polys, w, h, fill, o = {}) => { const parts = [[]];   // một Path tối đa 200 bước: dài hơn thì chia ra nhiều Path chồng nhau
  for (const p of polys) { const q = poly(p, w, h); if (parts[parts.length - 1].length + q.length > 195) parts.push([]); parts[parts.length - 1].push(...q); }
  return parts.length === 1 ? Path({ d: parts[0], fill, width: w, height: h, ...o }) : ZStack({ width: w, height: h, ...o }, ...parts.map(d => Path({ d, fill, width: w, height: h }))); };
const tickP = (s, c, seed = 1, o = {}) => { const k = s / 14; return Ink([brush([[1.6, 7.6], [5.3, 11.4], [12.6, 2.4]].map(p => p.map(v => v * k)), 2.7 * k, { seed, a: 0.8, b: 0.4, peak: 0.4, n: 14, rough: 0.05 })], s, s, c, o); };
const crossP = (s, c, seed = 1, o = {}) => { const k = s / 16, S = p => p.map(q => q.map(v => v * k)); return Ink([brush(S([[1.8, 1.8], [8, 7.4], [14.2, 13.8]]), 3.3 * k, { seed, a: 0.9, b: 0.6, n: 9 }), brush(S([[14.2, 2], [8.4, 8], [1.8, 14.4]]), 3.1 * k, { seed: seed + 9, a: 0.9, b: 0.5, n: 9 })], s, s, c, o); };
const status = I => (I.weak >= 0 ? AREAS[I.weak].n + " yếu" : I.sum === 0 ? "Bắt đầu" : I.left === 0 ? "Đủ hôm nay" : "Còn " + I.left + " mục");

// Chân dung theo bậc: đầu nhỏ lại, vai rộng ra, cổ dày lên
const HS = [1, 0.93, 0.86, 0.78], TW = [1, 1.04, 1.1, 1.17], NK = [1, 1.15, 1.4, 1.7], HUE = { P: PAPER, K: INK, G: "#6C6C70", S: "#D5D4D0", S2: "#55555A" };
const DEC = new Map(), dec = s => { if (!DEC.has(s)) DEC.set(s, s.split("|").map(p => { const v = p.split(" "), o = []; for (let i = 0; i < v.length; i += 2) o.push([v[i] / 4, v[i + 1] / 4]); return o; })); return DEC.get(s); };
// vòng mực sau lưng: đầy dần theo số điểm đã có trong cấp này
const enso = (I, k, w, h) => { const q = (I.xp % LV_STEP) / LV_STEP, cx = 100 * k, cy = 95 * k, R = 84 * k, at = (t, d = 0) => { const a = (125 + 340 * t) * Math.PI / 180, r = R + d * k + 1.2 * k * Math.sin(t * 9); return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; };
  const ring = Circle({ stroke: { color: INK, opacity: 0.16 }, lineWidth: 1, width: R * 2, height: R * 2, offset: { x: 0, y: cy - h / 2 } });
  if (!q) return [ring, Ink([blob(at(0)[0], at(0)[1], 6 * k, 3)], w, h, INK)];
  const n = Math.max(8, Math.round(70 * q)), line = (t0, d) => Array.from({ length: n }, (_, i) => at(t0 + (q - t0) * i / (n - 1), d));
  return [ring, ZStack({ width: w, height: h, id: "e" + (I.xp % LV_STEP), transition: "opacity", animation: { curve: "smooth", duration: 0.6 } }, Ink([brush(line(0, 0), 14 * k, { seed: 5, a: 0.7, b: 0.35, rough: 0.07, n, peak: 0.22 })], w, h, INK),
    ...(q > 0.3 ? [[2.6, 1.1], [-2.2, 1.2], [0.4, 0.8]].map(([d, lw], j) => Ink([brush(line(q * (0.4 + j * 0.06), d), lw * k, { seed: j + 1, a: 0.1, b: 0.9, rough: 0.35, n: Math.max(8, Math.round(n * 0.6)), peak: 0.7 })], w, h, PAPER)) : []))]; };
const portrait = (I, w) => {
  const T = I.tier, k = w / PW, h = k * PH, Y0 = 140, sx = f => ([x, y]) => [100 + (x - 100) * f, y], M = { h: ([x, y]) => [100 + (x - 100) * HS[T], Y0 + (y - Y0) * HS[T]], n: sx(NK[T]), b: sx(TW[T]), a: ([x, y]) => { const q = Math.min(1, Math.max(0, (y - 138) / 60)), h = [100 + (x - 100) * HS[T], Y0 + (y - Y0) * HS[T]], b = [100 + (x - 100) * TW[T], y]; return [h[0] + (b[0] - h[0]) * q, h[1] + (b[1] - h[1]) * q]; } };   // tay: phần trên theo đầu, phần dưới theo vai
  const put = (g, s) => dec(s).map(p => p.map(q => M[g](q).map(v => v * k))), draw = ([g, c, s]) => Ink(put(g, s), w, h, HUE[c]);
  return ZStack({ width: w, height: h, label: "Nhân vật cấp " + I.level }, ...enso(I, k, w, h), ...PORT.L.map(draw), ...(T === 3 ? PORT.ex.map(draw) : []),
    Ink(put("h", I.b[3] >= 3 || I.done[3] ? PORT.ms : PORT.mf), w, h, I.weak === 3 ? SEAL : INK),
    ZStack({ width: w, height: h, id: "pose" + I.pose + "t" + T, transition: "opacity", animation: { curve: "smooth", duration: 0.45 } }, ...PORT.P[I.pose + 1].map(draw)));
};
// con dấu của mỗi mục: icon ở giữa, vòng 5 đoạn quanh nó là số vạch 7 ngày
const segs = (from, to) => [0, 1, 2, 3, 4].filter(j => j >= from && j < to).flatMap(j => { const a = -90 + j * 72 + 8; return [["M", u01(0.5 + 0.46 * Math.cos(a * Math.PI / 180)), u01(0.5 + 0.46 * Math.sin(a * Math.PI / 180))], ["A", 0.5, 0.5, 0.46, a, a + 56]]; });
const seal = (I, i, s) => { const d = I.done[i], c = I.weak === i ? SEAL : INK, b = I.b[i], o = { width: s, height: s, lineCap: "round" }, lw = s * 0.07, z = s * 0.7;
  return ZStack({ width: s, height: s }, b < 5 ? Path({ d: segs(b, 5), stroke: { color: c, opacity: 0.15 }, lineWidth: lw, ...o }) : null, b > 0 ? Path({ d: segs(0, b), stroke: c, lineWidth: lw, ...o }) : null,
    d ? Ink([blob(z / 2, z / 2, z / 2 - 0.6, i + 3)], z, z, c, { id: "on" + I.cnt[i], transition: "scale", animation: { curve: "bouncy", duration: 0.5, value: I.cnt[i] } }) : null,
    Icon(AREAS[i].icon, { font: 17, style: d ? "fill" : "regular", color: d ? PAPER : c, effect: { value: I.cnt[i] } })); };
const nameOf = (I, i) => AREAS[i].n + (MULTI[i] && I.cnt[i] > 0 ? " " + I.cnt[i] : "");
const stamp = (I, i, s, o = {}) => Button({ action: "tick", args: { i }, label: (I.done[i] ? "Đã tích " : "Chưa tích ") + nameOf(I, i) + ", " + I.b[i] + " trên 5 vạch" }, VStack({ spacing: 4, ...o }, seal(I, i, s), t(nameOf(I, i), 13, "semibold", { color: I.weak === i ? SEAL : INK, minScale: 0.7 })));
const lvl = (I, size) => t("Cấp " + I.level, size, "bold", { minScale: 0.7, contentTransition: "numericText" });
const header = (I, size = 20) => HStack({ align: "center", maxWidth: "infinity" }, lvl(I, size), Spacer(), t(status(I), 13, "semibold", { color: I.weak >= 0 ? SEAL : GRAY }));
const root = { containerBackground: { linear: [PAPER, PAPER] }, tint: SEAL, color: INK, ...FULL };

const bleed = { ...root, fullBleed: true, padding: 0 };
const small = (ctx, I) => {
  const i = I.next, w = ctx.width * 0.62;
  return ZStack({ ...bleed, align: "bottomLeading" }, portrait(I, w),
    HStack({ ...FULL, spacing: 0, padding: { trailing: 16, vertical: 18 } }, Spacer(), VStack({ width: 56, maxHeight: "infinity", spacing: 0 }, lvl(I, 17), Spacer(),
      i >= 0 ? stamp(I, i, 46) : Button({ action: "undo", label: "Đủ rồi, bấm để bỏ một lần" }, VStack({ spacing: 4 }, ZStack({ width: 46, height: 46 }, Ink([blob(23, 23, 19, 3)], 46, 46, INK), tickP(20, PAPER, 2)), t("Đủ rồi", 13, "semibold"))))));
};
const medium = (ctx, I) => { const h = ctx.height, w = (h - 6) * PW / PH;
  return HStack({ ...bleed, spacing: 0, align: "bottom" }, portrait(I, w),
    VStack({ spacing: 14, maxWidth: "infinity", height: h, frameAlign: "center", padding: { leading: 10, trailing: 18 } }, header(I, 20),
      HStack({ spacing: 0, maxWidth: "infinity" }, AREAS.map((_, i) => stamp(I, i, 40, { maxWidth: "infinity" }))))); };
const hist = (ctx, i, w = 84) => { const td = todayOf(ctx), l = logOf(ctx, i); return Dots({ data: [6, 5, 4, 3, 2, 1, 0].map(k => (l.includes(td - k) ? 1 : 0)), columns: 7, gap: 0.3, color: INK, today: 6, width: w, height: 10 }); };
const line = (ctx, I, i) => Button({ action: "tick", args: { i }, label: (I.done[i] ? "Đã tích " : "Chưa tích ") + nameOf(I, i) + ", " + I.b[i] + " trên 5 vạch" }, HStack({ spacing: 10, width: 124, align: "center" }, seal(I, i, 46),
  VStack({ align: "leading", spacing: 5, maxWidth: "infinity", frameAlign: "leading" }, t(nameOf(I, i), 15, "semibold", { color: I.weak === i ? SEAL : INK }), hist(ctx, i, 66))));
const large = (ctx, I) => ZStack({ ...bleed, align: "bottomLeading" }, portrait(I, ctx.width * 0.58),
  VStack({ ...FULL, spacing: 0, padding: { horizontal: 20, top: 20, bottom: 24 } }, header(I, 28), Spacer(),
    HStack({ spacing: 0, maxWidth: "infinity" }, Spacer(), VStack({ spacing: 16, width: 124 }, AREAS.map((_, i) => line(ctx, I, i))))));
const minus = (I, i) => Button({ action: "untick", args: { i }, hidden: I.cnt[i] === 0 }, ZStack({ width: 32, height: 32, clip: "circle", border: { color: { color: INK, opacity: 0.3 }, width: 1.4 } }, Icon("minus", { font: 17, weight: "bold", label: "Bớt 1 lần " + AREAS[i].n })));
const rows = (ctx, I) => VStack({ spacing: 8, maxWidth: "infinity" }, AREAS.map((a, i) => HStack({ spacing: 14, align: "center" }, stamp(I, i, 46, { width: 56 }),
  VStack({ align: "leading", spacing: 6, maxWidth: "infinity", frameAlign: "leading" }, t(a.q, 15, "semibold"), hist(ctx, i, 98)), MULTI[i] ? minus(I, i) : null)));
const extraLarge = (ctx, I) => VStack({ ...root, spacing: 0 }, header(I, 28), portrait(I, Math.min(170, ctx.height * 0.28)), Spacer({ minLength: 8 }), rows(ctx, I));
const extraWide = (ctx, I) => HStack({ ...root, spacing: 32, align: "center" }, VStack({ spacing: 8, width: 300 }, header(I, 28), portrait(I, 220)), rows(ctx, I));

widget = {
  layout: 2,
  initialState: { log: [[], [], [], []], last: null }, refreshMinutes: 720,
  timeline(ctx) { return midnights(ctx.now); },
  leftOut: { small: ["untick"], medium: ["untick"], large: ["untick"] },
  actions: {
    tick(ctx, a) { const i = a?.i ?? 0, td = todayOf(ctx);
      if (MULTI[i]) {   // mỗi lần bấm +1 đến CAP, bấm thêm thì quay về 0 (để sửa nhầm)
        const c = cntOf(ctx, i);
        if (c >= CAP) { setCnt(ctx, i, 0); ctx.state.last = null; ctx.state.xp = Math.max(0, xpOf(ctx) - c); } else { setCnt(ctx, i, c + 1); ctx.state.last = i; ctx.state.xp = xpOf(ctx) + 1; }
        return; }
      const log = (ctx.state.log ??= [[], [], [], []]), arr = (log[i] ??= []);
      const on = !arr.includes(td); log[i] = on ? [...arr.filter(d => d > td - 14), td] : arr.filter(d => d !== td); ctx.state.last = on ? i : null; ctx.state.xp = Math.max(0, xpOf(ctx) + (on ? 1 : -1)); },
    untick(ctx, a) { const i = a?.i ?? 1, c = cntOf(ctx, i); if (c > 0) { setCnt(ctx, i, c - 1); ctx.state.last = c > 1 ? i : null; ctx.state.xp = Math.max(0, xpOf(ctx) - 1); } },
    undo(ctx) { const td = todayOf(ctx), log = (ctx.state.log ??= [[], [], [], []]);
      for (let i = 3; i >= 0; i--) { if (MULTI[i] && cntOf(ctx, i) > 0) { widget.actions.untick(ctx, { i }); return; }
        if (!MULTI[i] && (log[i] ?? []).includes(td)) { log[i] = log[i].filter(d => d !== td); ctx.state.last = null; ctx.state.xp = Math.max(0, xpOf(ctx) - 1); return; } } },
  },
  render(ctx) {
    const I = info(ctx), f = ctx.family;
    if (f === "small") return small(ctx, I);
    if (f === "medium") return medium(ctx, I);
    if (f === "large") return large(ctx, I);
    if (f === "extraLarge") return extraLarge(ctx, I);
    return extraWide(ctx, I);
  },
  extraWide: ctx => widget.render(ctx),
  lockScreen: {
    circular: ctx => { const I = info(ctx); return Gauge({ value: I.sum, min: 0, max: 20, valueLabel: String(I.level), label: "Cấp", style: "circularCapacity" }); },
    rectangular: ctx => { const I = info(ctx); return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" },
      Text("Nhân vật · Cấp " + I.level, { font: 15, weight: "semibold", lineLimit: 1 }), Text(status(I), { font: 15, lineLimit: 1 }), Progress({ value: I.sum, total: 20 })); },
    inline: ctx => { const I = info(ctx); return Text("Cấp " + I.level + " · " + status(I), { lineLimit: 1 }); },
  },
};
 
 
 
 
 
 
 
 
